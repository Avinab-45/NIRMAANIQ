import os
import cv2
import numpy as np

class ConstructionImageComparator:
    def __init__(self, min_match_count=10, max_features=1500):
        self.min_match_count = min_match_count
        self.orb = cv2.ORB_create(nfeatures=max_features)
        self.matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)

    def align_images(self, img_prev, img_curr):
        """
        Attempts feature-based perspective alignment (Homography) 
        from previous viewpoint to current site image.
        """
        gray1 = cv2.cvtColor(img_prev, cv2.COLOR_BGR2GRAY)
        gray2 = cv2.cvtColor(img_curr, cv2.COLOR_BGR2GRAY)

        kp1, des1 = self.orb.detectAndCompute(gray1, None)
        kp2, des2 = self.orb.detectAndCompute(gray2, None)

        if des1 is None or des2 is None or len(des1) < self.min_match_count or len(des2) < self.min_match_count:
            return None, 0.0, "Insufficient feature descriptors detected for reliable registration."

        # KNN matching with Lowe's ratio test
        matches = self.matcher.knnMatch(des1, des2, k=2)
        good_matches = []
        for m, n in matches:
            if m.distance < 0.75 * n.distance:
                good_matches.append(m)

        if len(good_matches) < self.min_match_count:
            return None, float(len(good_matches)), "Below minimum matching threshold; viewpoints may differ substantially."

        src_pts = np.float32([kp1[m.queryIdx].pt for m in good_matches]).reshape(-1, 1, 2)
        dst_pts = np.float32([kp2[m.trainIdx].pt for m in good_matches]).reshape(-1, 1, 2)

        H, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)
        inlier_ratio = float(np.sum(mask)) / max(1, len(mask)) if mask is not None else 0.0

        if H is None or inlier_ratio < 0.35:
            return None, inlier_ratio, "Homography rejected due to low RANSAC inlier consensus."

        h, w = img_curr.shape[:2]
        aligned_prev = cv2.warpPerspective(img_prev, H, (w, h))
        return aligned_prev, inlier_ratio, "Alignment successful"

    def detect_structural_changes(self, aligned_prev, img_curr, structural_masks_curr):
        """
        Computes structural change mask restricted to permanent building components.
        Ignores temporary items (workers, scaffolding, barriers).
        """
        gray_prev = cv2.cvtColor(aligned_prev, cv2.COLOR_BGR2GRAY)
        gray_curr = cv2.cvtColor(img_curr, cv2.COLOR_BGR2GRAY)

        # Apply mild Gaussian blur to suppress noise and surface dust
        diff = cv2.absdiff(
            cv2.GaussianBlur(gray_prev, (5, 5), 0),
            cv2.GaussianBlur(gray_curr, (5, 5), 0)
        )
        _, thresh = cv2.threshold(diff, 35, 255, cv2.THRESH_BINARY)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        change_mask = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)

        # Mask only inside detected structural elements
        if structural_masks_curr is not None and structural_masks_curr.any():
            change_mask = cv2.bitwise_and(change_mask, change_mask, mask=structural_masks_curr)

        total_pixels = img_curr.shape[0] * img_curr.shape[1]
        changed_pixels = int(np.count_nonzero(change_mask))
        change_ratio = round(changed_pixels / total_pixels, 4)

        return change_mask, change_ratio

    def compare_site_observations(self, img_prev, img_curr, prev_detections, curr_detections):
        """
        Full comparison pipeline evaluating visual delta, new components, and review status.
        """
        aligned_prev, alignment_score, align_msg = self.align_images(img_prev, img_curr)
        
        # Track newly observed permanent structural classes
        permanent_classes = {"structural_column", "structural_beam", "structural_slab", "rebar_bundle"}
        prev_structs = [d["class_name"] for d in prev_detections if d["class_name"] in permanent_classes]
        curr_structs = [d["class_name"] for d in curr_detections if d["class_name"] in permanent_classes]

        new_classes_detected = list(set(curr_structs) - set(prev_structs))
        
        # Determine review status
        needs_human_review = False
        review_reasons = []

        if aligned_prev is None:
            needs_human_review = True
            review_reasons.append(f"Image registration failed: {align_msg}")
        elif alignment_score < 0.50:
            needs_human_review = True
            review_reasons.append(f"Low alignment confidence ({alignment_score:.2f})")

        if len(new_classes_detected) > 0:
            review_reasons.append(f"Newly emerged structural classes: {new_classes_detected}")

        return {
            "alignment_successful": aligned_prev is not None,
            "alignment_confidence": round(alignment_score, 4),
            "align_message": align_msg,
            "new_structural_elements": new_classes_detected,
            "previous_structural_count": len(prev_structs),
            "current_structural_count": len(curr_structs),
            "human_review_required": needs_human_review,
            "review_reasons": review_reasons
        }
