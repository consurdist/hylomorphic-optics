#!/usr/bin/env python3
"""
Comprehensive tests for Digital Optics Simulation Framework.
"""
import unittest
import numpy as np
import math
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from digital_optics_simulator import (
    DigitalOpticsSimulator, 
    InterfaceMedium, 
    InformationRay, 
    InformationType
)


class TestDigitalOpticsSimulator(unittest.TestCase):
    """Test core digital optics functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.simulator = DigitalOpticsSimulator()
    
    def test_snells_law_basic(self):
        """Test basic Snell's Law calculation"""
        # Test normal incidence (should not bend)
        result = self.simulator.snells_law(1.5, 1.5, 0)
        self.assertAlmostEqual(result, 0, places=10)
        
        # Test refraction from less dense to more dense
        result = self.simulator.snells_law(1.0, 2.0, math.pi/4)  # 45 degrees
        self.assertIsNotNone(result)
        self.assertLess(result, math.pi/4)  # Should bend toward normal
        
        # Test total internal reflection
        result = self.simulator.snells_law(2.0, 1.0, math.pi/3)  # 60 degrees
        self.assertIsNone(result)  # Should be total internal reflection
    
    def test_snells_law_extreme_angles(self):
        """Test Snell's Law with extreme angles"""
        # Test grazing incidence (should give total internal reflection for n1 > n2)
        result = self.simulator.snells_law(1.5, 1.0, math.pi/2 - 0.001)
        self.assertIsNone(result)  # Total internal reflection expected
        
        # Test grazing incidence with n1 < n2 (should work)
        result = self.simulator.snells_law(1.0, 1.5, math.pi/2 - 0.001)
        self.assertIsNotNone(result)
        
        # Test very small angle
        result = self.simulator.snells_law(1.5, 1.0, 0.001)
        self.assertIsNotNone(result)
        self.assertAlmostEqual(result, 0.0015, places=5)  # Approximate
    
    def test_lensmakers_equation(self):
        """Test Lensmaker's Equation calculations"""
        # Test convex lens (positive focal length)
        f = self.simulator.lensmakers_equation(1.5, 2.0, 10, -10, 2)
        self.assertGreater(f, 0)  # Should be positive (converging)
        
        # Test concave lens (negative focal length)
        f = self.simulator.lensmakers_equation(1.5, 2.0, -10, 10, 2)
        self.assertLess(f, 0)  # Should be negative (diverging)
        
        # Test thin lens approximation
        f = self.simulator.lensmakers_equation(1.5, 2.0, 10, -10, 0.1)
        self.assertIsNotNone(f)
    
    def test_interface_media(self):
        """Test interface media definitions"""
        # Check all standard media are defined
        expected_media = ['text', 'text_icons', 'multimedia', 'ar_vr', 'expert', 'novice']
        for medium in expected_media:
            self.assertIn(medium, self.simulator.media)
        
        # Check refractive index ranges are reasonable
        for name, medium in self.simulator.media.items():
            self.assertGreaterEqual(medium.base_refractive_index, 1.0)
            self.assertLessEqual(medium.base_refractive_index, 3.0)
    
    def test_information_ray_propagation(self):
        """Test information ray propagation"""
        ray = InformationRay(
            origin=(0, 0),
            direction=0,  # Rightward
            intensity=0.8,
            information_type=InformationType.FUNCTIONAL,
            wavelength=0.5
        )
        
        # Propagate ray
        new_position = ray.propagate(10)
        self.assertAlmostEqual(new_position[0], 10)
        self.assertAlmostEqual(new_position[1], 0)
        
        # Propagate at 45 degrees
        ray.direction = math.pi/4
        new_position = ray.propagate(10 * math.sqrt(2))
        self.assertAlmostEqual(new_position[0], 10, places=5)
        self.assertAlmostEqual(new_position[1], 10, places=5)
    
    def test_aberration_calculation(self):
        """Test aberration calculation"""
        # Create simple media map
        media_map = np.ones((10, 10)) * 1.5
        
        # Calculate aberrations for different information types
        for info_type in InformationType:
            aberrations = self.simulator.calculate_aberrations(media_map, info_type)
            
            # Check all aberration types present
            self.assertIn('chromatic', aberrations)
            self.assertIn('spherical', aberrations)
            self.assertIn('coma', aberrations)
            self.assertIn('distortion', aberrations)
            self.assertIn('total', aberrations)
            
            # Total should be weighted sum
            self.assertGreaterEqual(aberrations['total'], 0)
    
    def test_cognitive_path_calculation(self):
        """Test optimal path calculation"""
        # Create simple media map (uniform)
        media_map = np.ones((10, 10)) * 1.5
        
        start = (0, 0)
        end = (9, 9)
        
        path = self.simulator.calculate_cognitive_path(start, end, media_map)
        
        # Path should have at least start and end points
        self.assertGreaterEqual(len(path), 2)
        self.assertEqual(path[0], start)
        self.assertEqual(path[-1], end)
        
        # Points should be within bounds
        for point in path:
            self.assertGreaterEqual(point[0], 0)
            self.assertGreaterEqual(point[1], 0)
            self.assertLessEqual(point[0], 10)
            self.assertLessEqual(point[1], 10)


class TestInterfaceMedium(unittest.TestCase):
    """Test InterfaceMedium class"""
    
    def test_medium_creation(self):
        """Test creating interface media"""
        medium = InterfaceMedium("test", 1.5)
        self.assertEqual(medium.name, "test")
        self.assertEqual(medium.base_refractive_index, 1.5)
        self.assertEqual(medium.absorption_coefficient, 0.0)
        
        # Check default anisotropy
        self.assertIn("horizontal", medium.anisotropy)
        self.assertIn("vertical", medium.anisotropy)
        self.assertIn("depth", medium.anisotropy)
    
    def test_anisotropic_medium(self):
        """Test anisotropic media"""
        anisotropy = {"horizontal": 1.0, "vertical": 0.8, "depth": 1.2}
        medium = InterfaceMedium("anisotropic", 1.5, anisotropy, 0.1)
        
        self.assertEqual(medium.anisotropy["horizontal"], 1.0)
        self.assertEqual(medium.anisotropy["vertical"], 0.8)
        self.assertEqual(medium.anisotropy["depth"], 1.2)
        self.assertEqual(medium.absorption_coefficient, 0.1)


class TestInformationTypes(unittest.TestCase):
    """Test information type handling"""
    
    def test_information_type_enum(self):
        """Test InformationType enum"""
        types = list(InformationType)
        self.assertEqual(len(types), 4)
        
        # Check all types exist
        self.assertIn(InformationType.FUNCTIONAL, types)
        self.assertIn(InformationType.AESTHETIC, types)
        self.assertIn(InformationType.ETHICAL, types)
        self.assertIn(InformationType.TEMPORAL, types)
        
        # Check string values
        self.assertEqual(InformationType.FUNCTIONAL.value, "functional")
        self.assertEqual(InformationType.AESTHETIC.value, "aesthetic")
        self.assertEqual(InformationType.ETHICAL.value, "ethical")
        self.assertEqual(InformationType.TEMPORAL.value, "temporal")


class TestPerformance(unittest.TestCase):
    """Test performance and edge cases"""
    
    def setUp(self):
        self.simulator = DigitalOpticsSimulator()
    
    def test_large_media_map_performance(self):
        """Test with large media maps"""
        # Create 100x100 media map
        media_map = np.random.rand(100, 100) * 1.0 + 1.0
        
        # Calculate aberrations should complete quickly
        import time
        start = time.time()
        aberrations = self.simulator.calculate_aberrations(
            media_map, 
            InformationType.FUNCTIONAL
        )
        elapsed = time.time() - start
        
        self.assertLess(elapsed, 2.0)  # Should complete in under 2 seconds
        self.assertIn('total', aberrations)
    
    def test_edge_cases(self):
        """Test edge cases and error handling"""
        # Zero refractive index should raise error
        with self.assertRaises(ValueError):
            self.simulator.snells_law(0, 1.5, math.pi/4)
        
        with self.assertRaises(ValueError):
            self.simulator.snells_law(1.5, 0, math.pi/4)
        
        # Lensmaker with zero n1 should raise error
        with self.assertRaises(ValueError):
            self.simulator.lensmakers_equation(0, 1.5, 10, -10, 2)
        
        # Large angle but not beyond critical angle
        # For n1=1.5, n2=1.0, critical angle = arcsin(1.0/1.5) ≈ 0.73 rad ≈ 41.8°
        # At angle = π * 0.9 ≈ 2.827 rad ≈ 162°, which is > critical angle
        # But sin(162°) ≈ 0.309, so sin_theta2 = 1.5 * 0.309 = 0.4635 < 1
        result = self.simulator.snells_law(1.5, 1.0, math.pi * 0.9)
        self.assertIsNotNone(result)  # Should still refract, not total reflection
        
        # Test angle beyond critical: 60° > 41.8°
        result = self.simulator.snells_law(1.5, 1.0, math.pi/3)  # 60 degrees
        self.assertIsNone(result)  # Should be total internal reflection


def run_comprehensive_tests():
    """Run all tests and generate report"""
    print("Running Comprehensive Digital Optics Tests")
    print("=" * 60)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestDigitalOpticsSimulator)
    suite.addTests(loader.loadTestsFromTestCase(TestInterfaceMedium))
    suite.addTests(loader.loadTestsFromTestCase(TestInformationTypes))
    suite.addTests(loader.loadTestsFromTestCase(TestPerformance))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Generate report
    print("\n" + "=" * 60)
    print("Test Summary:")
    print(f"  Tests run: {result.testsRun}")
    print(f"  Failures: {len(result.failures)}")
    print(f"  Errors: {len(result.errors)}")
    
    if result.wasSuccessful():
        print("✅ All tests passed!")
        return True
    else:
        print("❌ Some tests failed")
        return False


if __name__ == "__main__":
    success = run_comprehensive_tests()
    exit(0 if success else 1)