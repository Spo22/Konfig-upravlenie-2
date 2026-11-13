import re
from dataclasses import dataclass, field
from urllib.request import urlopen
from xml.etree import ElementTree

from .config import COORDINATE

POM_TIMEOUT = 20
PROPERTY_PASSES = 32
PROPERTY = re.compile(r"\$\{([^}]+)\}")
RUNTIME_SCOPES = {"compile", "runtime"}


@dataclass
class Model:
    properties: dict = field(default_factory=dict)
    managed: dict = field(default_factory=dict)
    declared: dict = field(default_factory=dict)


def resolve(value, properties):
    for _ in range(PROPERTY_PASSES):
        expanded = PROPERTY.sub(
            lambda match: properties.get(match[1], match[0]), value
        )
        if expanded == value:
            return expanded
        value = expanded
    return value


def gav(element, properties, default_version=""):
    fields = ("groupId", "artifactId", "version")
    return tuple(
        resolve(element.findtext(name, fallback).strip(), properties)
        for name, fallback in zip(fields, ("", "", default_version))
    )


def coordinate(parts):
    value = ":".join(parts)
    if not COORDINATE.fullmatch(value):
        raise ValueError(f"Unsupported or incomplete Maven coordinate: {value}")
    return value


def project_properties(package, root, parent):
    properties = parent.properties.copy()
    properties.update(
        (item.tag, (item.text or "").strip())
        for item in root.findall("properties/*")
    )
    names = ("groupId", "artifactId", "version")
    for name, value in zip(names, package.split(":")):
        properties[f"project.{name}"] = value
        properties[f"pom.{name}"] = value
    return properties


def pom_url(repository, package):
    group, artifact, version = coordinate(package.split(":")).split(":")
    group_path = group.replace(".", "/")
    filename = f"{artifact}-{version}.pom"
    return f"{repository}/{group_path}/{artifact}/{version}/{filename}"


def read_pom(url):
    try:
        with urlopen(url, timeout=POM_TIMEOUT) as response:
            root = ElementTree.parse(response).getroot()
    except (OSError, ElementTree.ParseError) as error:
        raise ValueError(f"{url}: {error}") from error
    for element in root.iter():
        element.tag = element.tag.rsplit("}", maxsplit=1)[-1]
    return root


class MavenRepository:
    def __init__(self, url, reader=read_pom):
        self.url = url.rstrip("/")
        self.reader = reader
        self.models = {}
        self.active = set()

    def model(self, package):
        if package in self.active:
            raise ValueError(f"Cyclic POM parent or BOM: {package}")
        if package not in self.models:
            self.active.add(package)
            try:
                self.models[package] = self.load_model(package)
            finally:
                self.active.remove(package)
        return self.models[package]

    def load_model(self, package):
        root = self.reader(pom_url(self.url, package))
        parent_node = root.find("parent")
        parent = Model()
        if parent_node is not None:
            local = project_properties(package, root, parent)
            parent = self.model(coordinate(gav(parent_node, local)))
        properties = project_properties(package, root, parent)
        managed = self.management(root, properties, parent.managed)
        declared = parent.declared.copy()
        for item in root.findall("dependencies/dependency"):
            group, artifact, version = gav(item, properties)
            key = (group, artifact)
            scope = item.findtext("scope", "").strip()
            optional = item.findtext("optional", "").strip()
            declared[key] = (version, scope, optional)
        return Model(properties, managed, declared)

    def management(self, root, properties, inherited):
        managed = inherited.copy()
        imported = {}
        explicit = {}
        path = "dependencyManagement/dependencies/dependency"
        for item in root.findall(path):
            group, artifact, version = gav(item, properties)
            scope = resolve(item.findtext("scope", "").strip(), properties)
            kind = resolve(item.findtext("type", "jar").strip(), properties)
            if scope == "import" and kind == "pom":
                bom = self.model(coordinate((group, artifact, version)))
                for key, entry in bom.managed.items():
                    imported.setdefault(key, entry)
            else:
                explicit[group, artifact] = (version, scope)
        managed.update(imported)
        managed.update(explicit)
        return managed

    def dependencies(self, package):
        model = self.model(package)
        result = []
        for key, (version, scope, optional) in model.declared.items():
            fallback = model.managed.get(key, ("", ""))
            fallback_version, fallback_scope = fallback
            scope = resolve(scope or fallback_scope, model.properties)
            optional = resolve(optional, model.properties)
            if (scope or "compile") in RUNTIME_SCOPES and optional != "true":
                result.append(coordinate((*key, version or fallback_version)))
        return result
