from typing import List, Dict, Any, Optional

class ConstructionProgressEstimator:
    """
    Nirmaan IQ Multi-Modal Progress Engine.
    Correlates YOLO11 visual evidence + temporal image comparison with
    PostgreSQL BOQ quantities and schedule plan items.
    """

    def __init__(self):
        # Mapping visual detections to target BOQ activities
        self.class_to_activity_map = {
            "structural_column": "RCC Column Casting & Formwork",
            "structural_beam": "RCC Beam Casting & Reinforcement",
            "structural_slab": "Floor Slab Concrete Pouring",
            "rebar_bundle": "Steel Reinforcement Staging & Tying",
            "scaffolding": "External Scaffolding & Formwork Staging",
            "machinery": "Excavation & Heavy Earthwork Operations"
        }

    def correlate_visual_evidence(self, visual_detections: List[Dict[str, Any]], planned_boq: List[Dict[str, Any]]):
        """
        Cross-references detected construction objects with planned BOQ line items.
        Does NOT fabricate physical quantities; assigns verified visual support flags.
        """
        detected_classes = set(d["class_name"] for d in visual_detections if d.get("confidence", 0) >= 0.50)
        
        correlated_items = []
        for item in planned_boq:
            activity_name = item["activity_name"]
            unit = item["unit"]
            planned_qty = item["planned_quantity"]
            verified_qty = item.get("verified_quantity", 0.0)
            
            # Identify if visual evidence exists
            matched_classes = [c for c, act in self.class_to_activity_map.items() if act == activity_name and c in detected_classes]
            has_visual_support = len(matched_classes) > 0
            
            # Progress calculation with strict audit controls
            if planned_qty <= 0:
                activity_progress = 0.0
                status = "ERROR_ZERO_PLANNED_QUANTITY"
            else:
                raw_progress = (verified_qty / planned_qty) * 100.0
                if verified_qty > planned_qty:
                    activity_progress = 100.0
                    status = "FLAGGED_QUANTITY_OVERRUN_REQUIRES_AUDIT"
                elif verified_qty > 0 and has_visual_support:
                    activity_progress = round(raw_progress, 2)
                    status = "VERIFIED_WITH_VISUAL_EVIDENCE"
                elif verified_qty > 0 and not has_visual_support:
                    activity_progress = round(raw_progress, 2)
                    status = "WARNING_UNVERIFIED_MEASUREMENT_NO_VISUAL_MATCH"
                elif has_visual_support and verified_qty == 0:
                    activity_progress = 0.0
                    status = "VISUAL_CHANGE_DETECTED_AWAITING_FIELD_MEASUREMENT"
                else:
                    activity_progress = 0.0
                    status = "NOT_STARTED"

            correlated_items.append({
                "activity_id": item["activity_id"],
                "activity_name": activity_name,
                "unit": unit,
                "planned_quantity": planned_qty,
                "verified_quantity": verified_qty,
                "weight": item.get("weight", 1.0),
                "visual_evidence_present": has_visual_support,
                "matched_vision_classes": matched_classes,
                "activity_progress_percent": activity_progress,
                "status": status,
                "requires_human_approval": status.startswith("FLAGGED") or status.startswith("WARNING") or status.startswith("VISUAL_CHANGE")
            })

        return correlated_items

    def calculate_overall_progress(self, correlated_items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculates weighted total progress with audit trails.
        overall_progress = sum(activity_weight * activity_progress) / sum(activity_weight)
        """
        total_weight = sum(item["weight"] for item in correlated_items)
        if total_weight <= 0:
            return {"overall_progress_percent": 0.0, "status": "INVALID_WEIGHTS"}

        weighted_sum = sum(item["weight"] * item["activity_progress_percent"] for item in correlated_items)
        overall_pct = round(weighted_sum / total_weight, 2)
        
        pending_approvals = [item for item in correlated_items if item["requires_human_approval"]]

        return {
            "overall_progress_percent": overall_pct,
            "total_activities": len(correlated_items),
            "pending_approvals_count": len(pending_approvals),
            "audit_status": "APPROVED" if len(pending_approvals) == 0 else "ACTION_REQUIRED_HUMAN_VERIFICATION",
            "activities_summary": correlated_items
        }
