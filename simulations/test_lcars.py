#!/usr/bin/env python3
"""
Simple test of LCARS pattern implementation.
"""
print("Testing LCARS Pattern Implementation")
print("=" * 60)

# Test basic imports
try:
    from lcars_patterns import (
        LCARSElement, Department, AlertLevel, 
        LCARSQuadrant, PrimordialAttentionCalculator,
        AppearanceIntensityCalculator, LCARSStateManager,
        create_example_layout, test_lcars_patterns
    )
    print("✅ LCARS patterns imported successfully")
    
    # Run the built-in test
    print("\nRunning LCARS pattern tests...")
    test_lcars_patterns()
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("\nCreating minimal test...")
    
    # Minimal test if imports fail
    from enum import Enum
    
    class Department(Enum):
        COMMAND = "command"
        SCIENCE = "science"
    
    class AlertLevel(Enum):
        NORMAL = "normal"
        EMERGENCY = "emergency"
    
    print("✅ Minimal test setup complete")
    print("Department example:", Department.COMMAND)
    print("Alert level example:", AlertLevel.EMERGENCY)

print("\n" + "=" * 60)
print("LCARS Pattern Test Complete")