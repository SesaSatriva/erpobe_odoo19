from collections import defaultdict
from decimal import Decimal

try:
    from .calculations import dec, weighted_average, classify_difference
except ImportError:
    from calculations import dec, weighted_average, classify_difference


def key_int(row, name):
    value = row.get(name)
    return int(value) if value is not None else None


def verify_cpmk(reader):
    grades = reader.cpmk_grade_rows()
    allocations = reader.cpmk_allocations()
    components = reader.component_grades()

    allocation_map = defaultdict(list)
    for row in allocations:
        allocation_map[(row["rps_id"], row["cpmk_id"])].append(row)

    component_map = defaultdict(list)
    for row in components:
        component_map[
            (row["krs_line_id"], row["rps_id"], row["rps_komponen_id"])
        ].append(row)

    results = []
    for grade in grades:
        result = {
            "level": "CPMK",
            "grade_id": grade["id"],
            "mahasiswa_id": grade["mahasiswa_id"],
            "nim": grade["nim"],
            "prodi": grade["prodi_name"],
            "cpmk_id": grade["cpmk_id"],
            "cpmk": grade["kode_cpmk"],
            "mk": grade["kode_mk"],
            "system_value": dec(grade["nilai_cpmk"]),
            "manual_value": None,
            "numerator": None,
            "denominator": None,
            "detail": [],
        }
        eligible = (
            grade["rps_status"] == "final"
            and grade["krs_state"] == "approved"
            and grade["rps_id"] is not None
            and grade["krs_line_id"] is not None
        )
        if eligible:
            numerator = Decimal("0")
            denominator = Decimal("0")
            for allocation in allocation_map[(grade["rps_id"], grade["cpmk_id"])]:
                snapshot_id = allocation["rps_komponen_id"]
                if not snapshot_id or not allocation["snapshot_aktif"]:
                    continue
                matching = [
                    item for item in component_map[
                        (grade["krs_line_id"], grade["rps_id"], snapshot_id)
                    ] if item["is_graded"]
                ]
                if not matching:
                    continue
                component_value = dec(matching[0]["nilai"])
                snapshot_bobot = dec(allocation["snapshot_bobot"])
                allocation_weight = dec(allocation["bobot_komponen_cpmk"])
                if component_value is None or snapshot_bobot is None or allocation_weight is None:
                    continue
                attribution = snapshot_bobot * allocation_weight / Decimal("100")
                contribution = component_value * attribution
                numerator += contribution
                denominator += attribution
                result["detail"].append({
                    "component": allocation["component_name"],
                    "value": component_value,
                    "rps_weight": snapshot_bobot,
                    "allocation": allocation_weight,
                    "contribution": contribution,
                })
            if denominator > 0:
                result["numerator"] = numerator
                result["denominator"] = denominator
                result["manual_value"] = numerator / denominator
            else:
                result["reason"] = "denominator zero or no eligible graded components"
        else:
            result["reason"] = "RPS or KRS prerequisite not met"

        if result["manual_value"] is None:
            status, difference = "NOT COMPARABLE", None
        else:
            status, difference = classify_difference(
                result["manual_value"], result["system_value"]
            )
        result["status"] = status
        result["difference"] = difference
        results.append(result)
    return results


def verify_mk(reader):
    grades = reader.mk_grade_rows()
    weights = reader.mk_weights()
    cpmk_grades = reader.cpmk_grade_rows()

    weights_by_rps = defaultdict(list)
    for row in weights:
        weights_by_rps[row["rps_id"]].append(row)

    cpmk_map = {}
    for row in cpmk_grades:
        if not row["is_available"]:
            continue
        key = (
            row["mahasiswa_id"],
            row["krs_line_id"],
            row["rps_id"],
            row["cpmk_id"],
        )
        cpmk_map[key] = dec(row["nilai_cpmk"])

    results = []
    for grade in grades:
        result = {
            "level": "MK",
            "grade_id": grade["id"],
            "mahasiswa_id": grade["mahasiswa_id"],
            "nim": grade["nim"],
            "prodi": grade["prodi_name"],
            "mk": grade["kode_mk"],
            "system_value": dec(grade["nilai_mk"]),
            "manual_value": None,
            "numerator": None,
            "denominator": None,
            "detail": [],
        }
        eligible = (
            grade["rps_status"] == "final"
            and grade["krs_state"] == "approved"
            and grade["rps_id"] is not None
            and grade["krs_line_id"] is not None
        )
        if eligible:
            numerator = Decimal("0")
            denominator = Decimal("0")
            for weight_row in weights_by_rps[grade["rps_id"]]:
                weight = dec(weight_row["bobot_cpmk_mk"])
                cpmk_value = cpmk_map.get((
                    grade["mahasiswa_id"],
                    grade["krs_line_id"],
                    grade["rps_id"],
                    weight_row["cpmk_id"],
                ))
                if weight is None or weight <= 0 or cpmk_value is None:
                    continue
                contribution = cpmk_value * weight
                numerator += contribution
                denominator += weight
                result["detail"].append({
                    "cpmk_id": weight_row["cpmk_id"],
                    "value": cpmk_value,
                    "weight": weight,
                    "contribution": contribution,
                })
            if denominator > 0:
                result["numerator"] = numerator
                result["denominator"] = denominator
                result["manual_value"] = numerator / denominator
            else:
                result["reason"] = "denominator zero or no available CPMK grades"
        else:
            result["reason"] = "RPS or KRS prerequisite not met"

        if result["manual_value"] is None:
            status, difference = "NOT COMPARABLE", None
        else:
            status, difference = classify_difference(
                result["manual_value"], result["system_value"]
            )
        result["status"] = status
        result["difference"] = difference
        results.append(result)
    return results


def verify_cpl(reader):
    grades = reader.cpl_grade_rows()
    cpmk_grades = reader.cpmk_grade_rows()
    mappings = reader.cpl_mappings()
    course_mappings = reader.course_cpl_mappings()

    mappings_by_cpl = defaultdict(list)
    for row in mappings:
        mappings_by_cpl[row["cpl_id"]].append(row)

    mapped_courses = defaultdict(set)
    for row in course_mappings:
        mapped_courses[row["cpl_id"]].add(row["mk_id"])

    grade_map = {}
    for row in cpmk_grades:
        if not row["is_available"]:
            continue
        key = (row["mahasiswa_id"], row["cpmk_id"])
        candidate = dec(row["nilai_cpmk"])
        current = grade_map.get(key)
        if candidate is not None and (
            current is None
            or candidate > current["value"]
            or (
                candidate == current["value"]
                and (
                    row["rps_id"] or 0,
                    row["krs_line_id"] or 0,
                    row["id"],
                )
                > (
                    current["rps_id"] or 0,
                    current["krs_line_id"] or 0,
                    current["id"],
                )
            )
        ):
            grade_map[key] = {
                "value": candidate,
                "rps_id": row["rps_id"],
                "krs_line_id": row["krs_line_id"],
                "id": row["id"],
            }

    weight_lines = reader.mk_weights()
    weights_by_rps = defaultdict(list)
    for row in weight_lines:
        weights_by_rps[row["rps_id"]].append(row)

    results = []
    for grade in grades:
        result = {
            "level": "CPL",
            "grade_id": grade["id"],
            "mahasiswa_id": grade["mahasiswa_id"],
            "nim": grade["nim"],
            "prodi": grade["prodi_name"],
            "cpl": grade["kode_cpl"],
            "system_value": dec(grade["nilai_cpl"]),
            "manual_value": None,
            "numerator": None,
            "denominator": None,
            "detail": [],
        }
        numerator = Decimal("0")
        denominator = Decimal("0")
        course_ids = mapped_courses.get(grade["cpl_id"], set())
        for mapping in mappings_by_cpl[grade["cpl_id"]]:
            cpmk_id = mapping["cpmk_id"]
            cpmk_row = next(
                (row for row in cpmk_grades if row["cpmk_id"] == cpmk_id),
                None,
            )
            if cpmk_row is None:
                continue
            if cpmk_row["prodi_id"] != grade["prodi_id"]:
                continue
            if course_ids and cpmk_row["cpmk_mk_id"] not in course_ids:
                continue
            selected = grade_map.get((grade["mahasiswa_id"], cpmk_id))
            if not selected:
                continue
            weight = dec(mapping["bobot_cpl_cpmk"])
            if weight is not None and weight <= 0:
                weight = None
                for weight_row in weights_by_rps[selected["rps_id"]]:
                    if weight_row["cpmk_id"] == cpmk_id:
                        weight = dec(weight_row["bobot_cpmk_mk"])
                        break
            if weight is None or weight <= 0:
                continue
            cpmk_value = selected["value"]
            contribution = cpmk_value * weight
            numerator += contribution
            denominator += weight
            result["detail"].append({
                "cpmk_id": cpmk_id,
                "mk_id": cpmk_row["cpmk_mk_id"],
                "value": cpmk_value,
                "weight": weight,
                "contribution": contribution,
            })
        if denominator > 0:
            result["numerator"] = numerator
            result["denominator"] = denominator
            result["manual_value"] = max(
                Decimal("0"),
                min(Decimal("100"), numerator / denominator),
            )
        else:
            result["reason"] = "denominator zero or no valid CPL mappings"

        if result["manual_value"] is None:
            status, difference = "NOT COMPARABLE", None
        else:
            status, difference = classify_difference(
                result["manual_value"], result["system_value"]
            )
        result["status"] = status
        result["difference"] = difference
        results.append(result)
    return results
