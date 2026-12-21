"""Editable-document adapter. Uses the model owner's existing archive reader/writer.
All in-memory references belong to one candidate. Never write into a source archive.
"""
from __future__ import annotations

import hashlib
import re
import uuid
import xml.etree.ElementTree as ET
from copy import deepcopy
from pathlib import Path

from PIL import Image


def field(record, name):
    """Prefer declared or inherited fields over fields on nested objects."""
    cursor = record
    while cursor is not None:
        value = cursor.find(f"./*[@xs.n='{name}']")
        if value is not None:
            return value
        cursor = cursor.find("./*[@xs.n='super']")
    return next(t for t in record.iter() if t.get("xs.n") == name)


def direct(record, name):
    return next(t for t in record if t.get("xs.n") == name)


def ref(record, name):
    return field(record, name).attrib["xs.ref"]


def ident(record):
    return record.attrib["xs.id"]


def member_id(record):
    return field(record, "id").attrib["idstr"]


def point(n, x, y):
    field(n, "x").text, field(n, "y").text = str(float(x)), str(float(y))


def affine(n, sx=1, sy=1, tx=0, ty=0, xy=0):
    for k, v in zip(("m00", "m01", "m02", "m10", "m11", "m12"), (sx, xy, tx, 0, sy, ty)):
        n.set(k, str(float(v)))


def link(parent, tag, rid):
    return ET.SubElement(parent, tag, {"xs.ref": rid})


def checked(folder, item):
    f = (folder / item["file"]).resolve()
    if f.parent != folder.resolve() or hashlib.sha256(f.read_bytes()).hexdigest() != item["sha256"]:
        raise ValueError(f"Stale or external asset: {f.name}")
    return f


def change_refs(record, mapping):
    for t in record.iter():
        r = t.get("xs.ref")
        if r in mapping:
            t.set("xs.ref", mapping[r])


def reset_previews(record):
    for t in record.iter("CImageIcon"):
        name = t.get("xs.n")
        t.clear()
        t.tag = "null"
        t.set("xs.n", name)


def cache_dimensions(obj, width, height):
    size = field(obj, "rawImageSize")
    size.set("width", str(width))
    size.set("height", str(height))
    affine(field(obj, "transformRawImageToCachedImage"))


class Document:
    def __init__(self, source: Path, namespace: str):
        from wardrobe_adapter import document_layout

        self.source = source.read_bytes()
        xml = document_layout(self.source)[-1]
        self.header = xml[:xml.index(b"<root")]
        self.root = ET.fromstring(xml)
        self.shared = self.root.find("shared")
        self.ids = {ident(t): t for t in self.shared}
        self.index = max(int(t.get("xs.idx", 0)) for t in self.root.iter())
        self.counter = max(int(k[1:]) for k in self.ids)
        self.ns = uuid.uuid5(uuid.NAMESPACE_URL, namespace)
        self.images = {}
        self.meshes = {member_id(i): i for i in self.shared.findall("CArtMeshSource")}
        self.parts = {member_id(i): i for i in self.shared.findall("CPartSource")}
        self.params = {self.ids[ref(i, "id")].get("idstr"): i for i in self.collection("_sources", "CParameterSource")}
        self.groups = {}
        self.materials = {}

    def collection(self, name, first_tag=None):
        return next(t for t in self.root.iter() if t.get("xs.n") == name and
                    (not first_tag or len(t) and t[0].tag == first_tag))

    def alloc(self):
        self.counter += 1
        self.index += 100
        return f"#{self.counter}", self.index

    def add(self, node):
        rid = ident(node)
        if rid in self.ids:
            raise ValueError(f"Duplicate record {rid}")
        self.ids[rid] = node
        self.shared.append(node)
        return node

    def clone(self, old, mapping=None, note=None):
        if isinstance(old, str):
            old = self.ids[old]
        rid, idx = self.alloc()
        item = deepcopy(old)
        item.set("xs.id", rid)
        item.set("xs.idx", str(idx))
        if note is not None:
            item.set("note", note)
        for t in item.iter():
            if t.get("uuid"):
                t.set("uuid", str(uuid.uuid5(self.ns, rid + "/" + t.get("uuid"))))
        change_refs(item, {ident(old): rid, **(mapping or {})})
        return self.add(item)

    def selector(self, spec):
        name = spec["id"]
        if name in self.params or not re.fullmatch(r"Param[A-Za-z0-9_]+", name):
            raise ValueError(f"Existing or invalid selector {name}")
        template = self.params[spec["from"]]
        old_id = ref(template, "id")
        old_guid = ref(template, "guid")
        pid = self.clone(old_id)
        pid.set("idstr", name)
        guid = self.clone(old_guid, note=name)
        p = deepcopy(template)
        change_refs(p, {old_id: ident(pid), old_guid: ident(guid)})
        field(p, "name").text = spec["name"]
        for key, value in [("minValue", "0.0"), ("maxValue", str(float(len(spec["states"]) - 1))),
                           ("defaultValue", "0.0"), ("isRepeat", "false"), ("decimalPlaces", "0")]:
            field(p, key).text = value
        self.collection("_sources", "CParameterSource").append(p)
        group = next(n for n in self.root.iter("carray_list") if n.get("xs.n") == "_childGuids"
                     and any(x.get("xs.ref") == old_guid for x in n))
        link(group, "CParameterGuid", ident(guid))
        keys, values = (self.collection("parameters." + s) for s in ("keys", "values"))
        val = deepcopy(values[next(i for i, t in enumerate(keys) if t.get("xs.ref") == old_id)])
        field(val, "isEnable").text = "false"
        link(keys, "CParameterId", ident(pid))
        values.append(val)
        self.params[name] = p
        return ident(guid)

    def part(self, name):
        if name in self.groups:
            return self.groups[name]
        if name in self.parts or not re.fullmatch(r"Part[A-Za-z0-9_]+", name):
            raise ValueError(f"Existing or invalid part {name}")
        model = next(t for t in reversed(list(self.parts.values()))
                     if len(field(t, "keyforms")) == 1 and not len(field(t, "_extensions"))
                     and field(t, "enableDrawOrderGroup").text == "false" and field(t, "parentGuid").tag == "CPartGuid"
                     and not len(field(t, "clipGuidList"))
                     and not field(t, "keyformGridSource").get("xs.ref"))
        original_guid = ref(model, "guid")
        original_form = ref(field(model, "keyforms")[0], "guid")
        guid = ident(self.clone(original_guid, note=name))
        part = self.clone(model, {original_guid: guid, original_form: ident(self.clone(original_form))})
        field(part, "id").set("idstr", name)
        field(part, "localName").text = name
        field(part, "_childGuids")[:] = []
        field(field(part, "keyforms")[0], "opacity").text = "1.0"
        parent = next(t for t in self.parts.values() if ref(t, "guid") == ref(part, "parentGuid"))
        link(field(parent, "_childGuids"), "CPartGuid", guid)
        link(self.collection("_sources", "CPartSource"), "CPartSource", ident(part))
        self.groups[name] = part
        return part

    def image(self, src, path, dims):
        image = self.clone(src)
        with Image.open(path) as file:
            if file.size != tuple(dims) or file.mode != "RGBA":
                raise ValueError(f"Inconsistent material {path.name}")
        buf = path.read_bytes()
        name = "outfit_" + ident(image)[1:] + ".png"
        self.images[name] = buf
        image.attrib.update(width=str(dims[0]), height=str(dims[1]), imageFileBuf_size=str(len(buf)),
                            previewFileBuf_size="0")
        field(image, "imageFileBuf").set("path", name)
        return ident(image)

    def add_materials(self, spec, folder: Path, psd_dir: str):
        """One additional page. Keep existing UVs, edit filters and atlas pages intact."""
        pages = self.collection("_textureAtlases")
        src = self.ids[pages[-1].get("xs.ref")]
        spec_page = spec["atlas"]
        size = spec_page["size"]
        cached = ref(src, "cachedAtlasImage")
        texture = next(t for t in self.shared.findall("GTexture2D") if ref(t, "srcImageResource") == cached)
        page_guid = ident(self.clone(ref(src, "guid"), note="Outfit"))
        cached_id = self.image(cached, checked(folder, spec_page), (size, size))
        mapping = {cached: cached_id, ref(src, "guid"): page_guid}
        new_page = self.clone(src, mapping)
        tex = self.clone(texture, mapping)
        field(tex, "name").text = field(new_page, "name").text = f"Texture{len(pages)}"
        field(new_page, "width").text = field(new_page, "height").text = str(size)
        cache_dimensions(new_page, size, size)
        entries = field(new_page, "modelImages")
        sample = entries[0]
        entries[:] = []
        link(pages, "CTextureAtlas", ident(new_page))

        group_list, raws = self.collection("_modelImageGroups"), self.collection("_rawImages")
        old_group = self.ids[group_list[-1].get("xs.ref")]
        old_model = field(old_group, "_modelImages")[0]
        old_layer = self.ids[ref(old_model, "layer")]
        old_doc = self.ids[ref(old_layer, "_layeredImage")]
        old_root = self.ids[ref(old_doc, "_rootLayer")]
        wrapper = next(t for t in raws if ref(t, "image") == ident(old_doc))
        if ref(old_model, "_filteredImage") != ref(old_layer, "imageResource"):
            raise ValueError("A simple unfiltered PSD layer is required as the material template")
        for sheet in spec["documents"]:
            checked(folder, sheet)
            filename = sheet["file"]
            doc_guid = ident(self.clone(ref(old_doc, "guid"), note=filename))
            doc = self.clone(old_doc, {ref(old_doc, "guid"): doc_guid})
            base_map = {ident(old_doc): ident(doc), ref(old_doc, "guid"): doc_guid}
            group = self.clone(old_group, base_map)
            root = self.clone(old_root, base_map)
            base_map.update({ident(old_root): ident(root), ident(old_group): ident(group)})
            change_refs(doc, base_map)
            field(doc, "name").text = filename
            field(doc, "width").text, field(doc, "height").text = map(str, sheet["size"])
            field(doc, "psdFile").text = psd_dir.rstrip("/") + "/" + filename
            field(doc, "psdFileLastModified").text = "0"
            field(group, "groupName").text = sheet["id"]
            children = field(root, "_children")
            children[:] = []
            layers = field(doc, "_layerEntryList")
            layers[:] = []
            link(layers, "CLayerGroup", ident(root))
            images = field(group, "_modelImages")
            images[:] = []
            imported = deepcopy(wrapper)
            change_refs(imported, base_map)
            for k in ("importedTimeMSec", "lastModifiedTimeMSec"):
                field(imported, k).text = "0"
            raws.append(imported)
            link(group_list, "CModelImageGroup", ident(group))

            for row in (r for r in spec["layers"] if r["sheet"] == sheet["id"]):
                name = row["id"]
                if name in self.materials or name in self.meshes:
                    raise ValueError(f"Duplicate material {name}")
                x, y, w, h = row["rect"]
                sx, sy, cx, cy = row["canvas"]
                u, v = row["atlas"]
                if u < 0 or v < 0 or u+w > size or v+h > size:
                    raise ValueError(f"Layer outside atlas: {name}")
                rid = self.image(ref(old_layer, "imageResource"), checked(folder, row), (w, h))
                m = {**base_map, ref(old_layer, "imageResource"): rid}
                layer = self.clone(old_layer, m)
                reset_previews(layer)
                field(layer, "name").text = field(layer, "layerName").text = name
                for dim, val in zip(("x", "y", "width", "height"), (x, y, w, h)):
                    field(field(layer, "boundsOnImageDoc"), dim).text = str(val)
                for parent in (children, layers):
                    link(parent, "CLayer", ident(layer))
                image_guid = ident(self.clone(ref(old_model, "guid"), note=name))
                mi = deepcopy(old_model)
                change_refs(mi, {**m, ident(old_layer): ident(layer), ref(old_model, "guid"): image_guid})
                reset_previews(mi)
                field(mi, "name").text = name
                rate, pivot = row["rig"].get("shear", (0, 0))
                xy = -rate * sx
                cx += xy * (y - pivot)
                affine(field(mi, "_materialLocalToCanvasTransform"), sx, sy, cx, cy, xy)
                cache_dimensions(mi, w, h)
                images.append(mi)
                entry = deepcopy(sample)
                field(entry, "modelImageGuid").set("xs.ref", image_guid)
                tr = (sx, sy, cx - sx*u - xy*v, cy - sy*v, xy)
                affine(field(entry, "atlasLocalToCanvasTransform"), *tr)
                point(field(entry, "position"), u, v)
                point(field(entry, "scale"), 1, 1)
                field(entry, "eulerAngle").text = "0.0"
                entries.append(entry)
                self.materials[name] = (image_guid, page_guid, ident(tex), tr)

    def mesh(self, template, row, donor):
        name = row["id"]
        part = self.part(row["rig"]["part"])
        img_guid, page_guid, texture, transform = self.materials[name]
        old_ext = self.ids[template.find(".//CTextureInputExtension").get("xs.ref")]
        old_region = self.ids[ref(old_ext, "currentTextureInputData")]
        guid = self.clone(ref(template, "guid"), note=name)
        old_form = ref(field(template, "keyforms")[0], "guid")
        node = self.clone(template, {ref(template, "guid"): ident(guid), old_form: ident(self.clone(old_form))})
        ext = self.clone(old_ext, {ident(template): ident(node), ref(old_ext, "_modelImageGuid"): img_guid})
        region = self.clone(old_region, {ident(old_ext): ident(ext), ref(old_region, "textureAtlasGuid"): page_guid})
        change_refs(ext, {ident(old_region): ident(region)})
        change_refs(node, {ident(old_ext): ident(ext)})
        affine(field(region, "inputImageLocalToCanvasTransform"), *transform)
        reset_previews(node)
        field(node, "id").set("idstr", name)
        field(node, "localName").text = name
        field(node, "texture").set("xs.ref", texture)
        field(node, "parentGuid").set("xs.ref", ref(part, "guid"))
        field(node, "targetDeformerGuid").set("xs.ref", ref(donor, "targetDeformerGuid"))
        link(field(part, "_childGuids"), "CDrawableGuid", ident(guid))
        link(self.collection("_sources", "CArtMeshSource"), "CArtMeshSource", ident(node))
        self.meshes[name] = node
        return node

    def save(self, output):
        from wardrobe_adapter import RawMember, document_layout, rebuild_caff_with_raw_members

        for t in self.root.iter():
            if t.tag in ("carray_list", "array_list") and "count" in t.attrib:
                t.set("count", str(len(t)))
            if t.get("xs.ref") and t.get("xs.ref") not in self.ids:
                raise ValueError(f"Unresolved link {t.attrib}")
        xml = self.header + ET.tostring(self.root, encoding="utf-8").replace(b"\n", b"\r\n") + b"\r\n\r\n"
        raw = [RawMember(k, v) for k, v in self.images.items()]
        if raw:
            result = rebuild_caff_with_raw_members(self.source, members=raw, replacement_main_xml=xml)
        else:
            # A second rigging pass keeps the existing PSDs and atlas byte-for-byte.
            from wardrobe_adapter import replace_document_xml
            result = replace_document_xml(self.source, xml)
        if document_layout(result)[-1] != xml:
            raise ValueError("Round-trip validation failed")
        with output.open("xb") as f:
            f.write(result)
        return hashlib.sha256(result).hexdigest()
