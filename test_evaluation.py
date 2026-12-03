"""
Unit tests for ForestEye evaluation module and nocturnal CLAHE preprocessing.
"""

import unittest
from PIL import Image
import numpy as np
from evaluate import generate_synthetic_ground_truth, compute_metrics
from detector import enhance_low_light_image, run_detection

class TestForestEyeMLPipeline(unittest.TestCase):
    
    def test_synthetic_ground_truth_generation(self):
        df = generate_synthetic_ground_truth(num_samples=50, seed=123)
        self.assertEqual(len(df), 50)
        self.assertIn("true_species", df.columns)
        self.assertIn("pred_species", df.columns)
        self.assertIn("confidence", df.columns)
        self.assertIn("latency_ms", df.columns)

    def test_compute_metrics(self):
        df = generate_synthetic_ground_truth(num_samples=100, seed=42)
        metrics = compute_metrics(df)
        
        self.assertIn("overall_accuracy", metrics)
        self.assertIn("average_inference_latency_ms", metrics)
        self.assertIn("tier_metrics", metrics)
        
        for tier in ["Critical Risk", "Moderate Risk", "Low Risk"]:
            self.assertIn(tier, metrics["tier_metrics"])
            t_metrics = metrics["tier_metrics"][tier]
            self.assertIn("Precision", t_metrics)
            self.assertIn("Recall", t_metrics)
            self.assertIn("F1-Score", t_metrics)
            self.assertIn("False_Positive_Rate", t_metrics)

    def test_enhance_low_light_image(self):
        # Create a dummy dark PIL image
        img_array = np.random.randint(10, 50, (100, 100, 3), dtype=np.uint8)
        img = Image.fromarray(img_array)
        
        enhanced = enhance_low_light_image(img)
        self.assertIsInstance(enhanced, Image.Image)
        self.assertEqual(enhanced.size, (100, 100))

    def test_run_detection_fallback(self):
        img = Image.new("RGB", (200, 200), color=(30, 30, 30))
        annotated_img, species, count, confidence, risk = run_detection(img, override_species="Auto-Detect (AI Model)")
        self.assertIsInstance(annotated_img, Image.Image)
        self.assertIsInstance(species, str)
        self.assertIn(risk, ["Critical Risk", "Moderate Risk", "Low Risk"])

    def test_sample_videos_detection(self):
        import cv2
        import os
        if os.path.exists("sampleData/tiger-01.mp4") and os.path.exists("sampleData/chital-01.mp4"):
            # Test tiger-01 detection
            cap = cv2.VideoCapture("sampleData/tiger-01.mp4")
            ret, frame = cap.read()
            cap.release()
            if ret:
                img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                _, species, _, _, risk = run_detection(img)
                self.assertEqual(species, "Tiger (Panthera tigris)")
                self.assertEqual(risk, "Critical Risk")
                
            # Test chital-01 detection
            cap = cv2.VideoCapture("sampleData/chital-01.mp4")
            ret, frame = cap.read()
            cap.release()
            if ret:
                img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                _, species, _, _, risk = run_detection(img)
                self.assertEqual(species, "Spotted Deer / Chital (Axis axis)")
                self.assertEqual(risk, "Low Risk")

if __name__ == "__main__":
    unittest.main()
