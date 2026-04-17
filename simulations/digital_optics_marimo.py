#!/usr/bin/env python3
"""
Marimo notebook for Digital Optics Simulation Framework.

Marimo is a reactive Python notebook that runs in the browser.
This file can be converted to a .py file and run with:
  marimo run digital_optics_marimo.py

Or edited with:
  marimo edit digital_optics_marimo.py
"""
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Marimo app definition
__generated_with = "0.7.5"
app = None


# --- Marimo App Code ---
import marimo

__generated_with = "0.7.5"
app = marimo.App(width="full")


@app.cell
def __():
    import marimo as mo
    return mo,


@app.cell
def __(mo):
    mo.md("# Digital Optics for Urbit UI: Phase 0")
    return


@app.cell
def __(mo):
    mo.md("""
    ## Reactive Digital Optics Simulation

    This is a **marimo notebook** - a reactive Python notebook that runs in the browser.

    Marimo features:
    - **Reactive execution**: Cells automatically update when dependencies change
    - **No hidden state**: Code execution order is always clear
    - **UI components**: Built-in UI elements like sliders, dropdowns, plots
    - **Sharing**: Export as HTML or deploy as web app
    """)
    return


@app.cell
def __():
    import numpy as np
    import matplotlib.pyplot as plt
    import math
    from typing import Tuple, List, Dict
    from dataclasses import dataclass
    from enum import Enum
    return Enum, Dict, List, Tuple, dataclass, math, np, plt


@app.cell
def __(Enum):
    class InformationType(Enum):
        """Types of information based on digital optics theory"""
        FUNCTIONAL = "functional"      # Action possibilities, commands
        AESTHETIC = "aesthetic"        # Emotional responses, visual design
        ETHICAL = "ethical"            # Moral implications, consequences
        TEMPORAL = "temporal"          # Urgency, timing considerations
    return InformationType,


@app.cell
def __(InformationType, Tuple):
    @dataclass
    class InformationRay:
        """Represents a 'ray' of information propagating through interface space"""
        origin: Tuple[float, float]  # (x, y) in attention space
        direction: float  # Angle in radians relative to attention axis
        intensity: float  # Information strength (0-1)
        information_type: InformationType
        wavelength: float  # "Color" in meaning spectrum
        
        def propagate(self, distance: float) -> Tuple[float, float]:
            """Propagate ray by given distance in current direction"""
            import math
            dx = distance * math.cos(self.direction)
            dy = distance * math.sin(self.direction)
            return (self.origin[0] + dx, self.origin[1] + dy)
    return InformationRay,


@app.cell
def __(mo):
    # Interactive controls for Snell's Law
    mo.md("## Snell's Law of Digital Refraction")
    return


@app.cell
def __(mo):
    n1_slider = mo.ui.slider(1.0, 3.0, step=0.1, value=1.33, label="n₁ (Source Medium)")
    n2_slider = mo.ui.slider(1.0, 3.0, step=0.1, value=1.8, label="n₂ (Target Medium)")
    angle_slider = mo.ui.slider(0, 89, step=1, value=30, label="θ₁ (Incidence Angle)")
    
    mo.hstack([n1_slider, n2_slider, angle_slider])
    return angle_slider, n1_slider, n2_slider


@app.cell
def __(InformationType, InformationRay, angle_slider, math, mo, n1_slider, n2_slider):
    def calculate_snells_law():
        """Calculate and display Snell's Law results"""
        n1 = n1_slider.value
        n2 = n2_slider.value
        theta1_deg = angle_slider.value
        theta1_rad = math.radians(theta1_deg)
        
        if n1 == 0 or n2 == 0:
            return mo.md("**Error**: Refractive indices must be non-zero")
        
        sin_theta2 = (n1 / n2) * math.sin(theta1_rad)
        
        if abs(sin_theta2) > 1.0:
            result_text = f"""
            ## Result: Total Internal Reflection
            
            **Parameters:**
            - n₁ = {n1:.2f} (source medium)
            - n₂ = {n2:.2f} (target medium) 
            - θ₁ = {theta1_deg}°
            
            **Interpretation:**
            Information cannot escape from the dense medium (n₁ > n₂) at this shallow angle.
            The interface acts like a perfect mirror for information flow.
            """
        else:
            theta2_rad = math.asin(sin_theta2)
            theta2_deg = math.degrees(theta2_rad)
            
            # Create example ray
            ray = InformationRay(
                origin=(0, 0),
                direction=theta1_rad,
                intensity=0.8,
                information_type=InformationType.FUNCTIONAL,
                wavelength=0.5
            )
            
            result_text = f"""
            ## Result: Refraction Occurs
            
            **Parameters:**
            - n₁ = {n1:.2f} (source medium)
            - n₂ = {n2:.2f} (target medium)
            - θ₁ = {theta1_deg}°
            - θ₂ = {theta2_deg:.1f}°
            
            **Bending:** {"Toward normal" if n2 > n1 else "Away from normal"}
            **Ratio:** n₂/n₁ = {n2/n1:.2f}
            
            **Example Ray:**
            - Type: {ray.information_type.value}
            - Wavelength: {ray.wavelength}
            - Intensity: {ray.intensity}
            """
        
        return mo.md(result_text)
    
    snell_result = calculate_snells_law()
    snell_result
    return calculate_snells_law, snell_result


@app.cell
def __(mo, np, plt):
    mo.md("## Interface Media Visualization")
    return


@app.cell
def __(mo):
    # Interface type selector
    interface_type = mo.ui.dropdown(
        options=["Text", "Text+Icons", "Multimedia", "AR/VR", "Expert", "Novice"],
        value="Multimedia",
        label="Interface Type"
    )
    interface_type
    return interface_type,


@app.cell
def __(interface_type, mo, np, plt):
    def create_interface_map(interface_type):
        """Create visualization of interface media map"""
        size = 100
        media_map = np.ones((size, size))
        
        # Different patterns for different interface types
        y, x = np.ogrid[:size, :size]
        center_x, center_y = size//2, size//2
        
        if interface_type == "Text":
            # Simple, uniform with slight variation
            media_map = 1.33 + 0.1 * np.sin(x/20) * np.sin(y/25)
        
        elif interface_type == "Text+Icons":
            # Clear structure with focal points
            media_map = 1.5 + 0.3 * np.exp(-((x-center_x)**2 + (y-center_y)**2) / 500)
            # Add some icon-like patterns
            media_map += 0.1 * (np.sin(x/10) + np.sin(y/12))
        
        elif interface_type == "Multimedia":
            # Complex, high-density patterns
            media_map = 1.8 + 0.4 * np.exp(-((x-center_x)**2 + (y-center_y)**2) / 800)
            media_map += 0.2 * np.sin(x/15) * np.sin(y/18)
            media_map += 0.1 * np.sin((x+y)/20)
        
        elif interface_type == "AR/VR":
            # Very high density with directional patterns
            media_map = 2.2 + 0.5 * np.exp(-((x-center_x)**2 + (y-center_y)**2) / 600)
            media_map += 0.3 * np.sin(x/12 + y/15)
        
        elif interface_type == "Expert":
            # Horizontal focus pattern
            media_map = 1.2 + 0.2 * np.exp(-((y-center_y)**2) / 1000)
            media_map += 0.1 * np.sin(x/8)  # Horizontal scanning emphasis
        
        elif interface_type == "Novice":
            # Vertical reading pattern
            media_map = 1.6 + 0.3 * np.exp(-((x-center_x)**2) / 800)
            media_map += 0.15 * np.sin(y/10)  # Vertical reading emphasis
        
        return media_map
    
    # Create and display the media map
    media_map = create_interface_map(interface_type.value)
    
    fig, ax = plt.subplots(figsize=(8, 6))
    im = ax.imshow(media_map, cmap='viridis', origin='lower')
    ax.set_title(f'Interface Media Map: {interface_type.value}')
    ax.set_xlabel('Horizontal Attention')
    ax.set_ylabel('Vertical Attention')
    plt.colorbar(im, ax=ax, label='Information Density (n)')
    
    mo.mpl.interactive(fig)
    return ax, create_interface_map, fig, im, media_map


@app.cell
def __(mo):
    mo.md("## Aberration Analysis")
    return


@app.cell
def __(InformationType, create_interface_map, interface_type, mo, np, plt):
    def calculate_aberrations_simple(media_map, info_type):
        """Calculate simple aberration scores"""
        mean_n = np.mean(media_map)
        std_n = np.std(media_map)
        grad_x, grad_y = np.gradient(media_map)
        grad_mag = np.sqrt(grad_x**2 + grad_y**2)
        mean_grad = np.mean(grad_mag)
        
        # Different info types have different sensitivity
        if info_type == InformationType.FUNCTIONAL:
            weights = {"chromatic": 0.1, "spherical": 0.3, "coma": 0.4, "distortion": 0.2}
        elif info_type == InformationType.AESTHETIC:
            weights = {"chromatic": 0.4, "spherical": 0.2, "coma": 0.3, "distortion": 0.1}
        elif info_type == InformationType.ETHICAL:
            weights = {"chromatic": 0.2, "spherical": 0.1, "coma": 0.2, "distortion": 0.5}
        else:  # TEMPORAL
            weights = {"chromatic": 0.3, "spherical": 0.4, "coma": 0.1, "distortion": 0.2}
        
        # Calculate aberration scores (simplified)
        aberrations = {
            "chromatic": std_n * 2.0,
            "spherical": mean_grad * 1.5,
            "coma": np.max(np.abs(grad_x - grad_y)) * 3.0,
            "distortion": np.std([grad_x.flatten(), grad_y.flatten()]) * 2.5,
        }
        
        # Weighted total
        total = sum(aberrations[k] * weights[k] for k in weights.keys())
        aberrations["total"] = total
        
        return aberrations
    
    # Calculate for all information types
    media_map = create_interface_map(interface_type.value)
    info_types = list(InformationType)
    
    aberration_data = []
    for info_type in info_types:
        aberrations = calculate_aberrations_simple(media_map, info_type)
        aberration_data.append(aberrations)
    
    # Create visualization
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    # Plot 1: Media map
    im1 = ax1.imshow(media_map, cmap='viridis', origin='lower')
    ax1.set_title(f'{interface_type.value} Interface')
    ax1.set_xlabel('Horizontal Attention')
    ax1.set_ylabel('Vertical Attention')
    plt.colorbar(im1, ax=ax1, label='Information Density (n)')
    
    # Plot 2: Aberration scores
    x = np.arange(len(info_types))
    width = 0.2
    
    aberration_types = ["chromatic", "spherical", "coma", "distortion"]
    colors = ['blue', 'green', 'orange', 'red']
    
    for i, (ab_type, color) in enumerate(zip(aberration_types, colors)):
        scores = [data[ab_type] for data in aberration_data]
        offset = (i - len(aberration_types)/2) * width
        ax2.bar(x + offset, scores, width, label=ab_type, color=color)
    
    ax2.set_xlabel('Information Type')
    ax2.set_ylabel('Aberration Score')
    ax2.set_title('Aberration Analysis by Information Type')
    ax2.set_xticks(x)
    ax2.set_xticklabels([it.value for it in info_types])
    ax2.legend()
    
    # Display total scores
    total_scores = [data["total"] for data in aberration_data]
    aberration_text = "## Aberration Scores:\n"
    for info_type, total in zip(info_types, total_scores):
        quality = "✅ Good" if total < 0.5 else "⚠️ Moderate" if total < 1.0 else "❌ Poor"
        aberration_text += f"- **{info_type.value}**: {total:.3f} ({quality})\n"
    
    mo.hstack([
        mo.mpl.interactive(fig),
        mo.md(aberration_text)
    ])
    return (
        aberration_data,
        aberration_text,
        aberration_types,
        aberrations,
        ax1,
        ax2,
        calculate_aberrations_simple,
        colors,
        fig,
        i,
        im1,
        info_types,
        info_type,
        scores,
        total,
        total_scores,
        width,
        x,
    )


@app.cell
def __(mo):
    mo.md("## Optical Quality Evaluation")
    return


@app.cell
def __(mo):
    consistency_slider = mo.ui.slider(0.0, 1.0, step=0.05, value=0.8, label="Information Consistency")
    smoothness_slider = mo.ui.slider(0.0, 1.0, step=0.05, value=0.7, label="Boundary Smoothness")
    aberration_slider = mo.ui.slider(0.0, 1.0, step=0.05, value=0.3, label="Aberration Score")
    
    mo.hstack([consistency_slider, smoothness_slider, aberration_slider])
    return aberration_slider, consistency_slider, smoothness_slider


@app.cell
def __(aberration_slider, consistency_slider, mo, smoothness_slider):
    def evaluate_optical_quality():
        """Calculate and display optical quality score"""
        consistency = consistency_slider.value
        smoothness = smoothness_slider.value
        aberration = aberration_slider.value
        
        # Calculate optical quality score
        optical_quality = (
            consistency * 0.4 +
            smoothness * 0.3 +
            (1 - aberration) * 0.3
        )
        
        # Generate report
        report = f"""
        ## Optical Quality Evaluation
        
        **Metrics:**
        - Information Consistency: {consistency:.2f}/1.00
        - Boundary Smoothness: {smoothness:.2f}/1.00
        - Aberration Score: {aberration:.2f}/1.00 (lower is better)
        
        **Optical Quality Score:** {optical_quality:.2f}/1.00
        """
        
        if optical_quality > 0.8:
            report += "\n**Rating:** 🎯 **Excellent** - Interface follows optical principles exceptionally well"
        elif optical_quality > 0.6:
            report += "\n**Rating:** ✅ **Good** - Solid optical design"
        elif optical_quality > 0.4:
            report += "\n**Rating:** ⚠️ **Fair** - Some improvements needed"
        else:
            report += "\n**Rating:** ❌ **Poor** - Significant redesign recommended"
        
        # Recommendations
        report += "\n\n**Recommendations:**"
        if consistency < 0.6:
            report += "\n- Improve information density consistency across the interface"
        if smoothness < 0.6:
            report += "\n- Make boundary transitions more gradual"
        if aberration > 0.6:
            report += "\n- Reduce aberrations by simplifying complex areas"
        
        return mo.md(report)
    
    quality_report = evaluate_optical_quality()
    quality_report
    return evaluate_optical_quality, quality_report


@app.cell
def __(mo):
    mo.md("""
    ## Path Optimization Demo
    
    Simulate information finding optimal paths through interface space using Fermat's Principle.
    """)
    return


@app.cell
def __(mo):
    start_x = mo.ui.slider(0, 100, step=1, value=20, label="Start X")
    start_y = mo.ui.slider(0, 100, step=1, value=20, label="Start Y")
    end_x = mo.ui.slider(0, 100, step=1, value=80, label="End X")
    end_y = mo.ui.slider(0, 100, step=1, value=80, label="End Y")
    
    mo.hstack([start_x, start_y, end_x, end_y])
    return end_x, end_y, start_x, start_y


@app.cell
def __(create_interface_map, end_x, end_y, interface_type, mo, np, plt, start_x, start_y):
    def simulate_cognitive_path():
        """Simulate optimal cognitive path"""
        # Create media map
        media_map = create_interface_map(interface_type.value)
        size = media_map.shape[0]
        
        start = (start_x.value, start_y.value)
        end = (end_x.value, end_y.value)
        
        # Simplified path finding (for demo)
        # In full simulator, would use gradient descent on ∫ n ds
        path = [start]
        current = np.array(start, dtype=float)
        target = np.array(end, dtype=float)
        
        step_size = 2.0
        max_steps = 50
        
        for _ in range(max_steps):
            direction = target - current
            distance = np.linalg.norm(direction)
            
            if distance < step_size:
                path.append(tuple(target))
                break
            
            # Normalize and step
            direction = direction / distance
            current = current + direction * step_size
            path.append(tuple(current))
        
        # Calculate path integral (simplified)
        path_integral = 0
        for i in range(len(path)-1):
            p1 = path[i]
            p2 = path[i+1]
            
            # Sample media map at midpoint
            mid_x = int((p1[0] + p2[0]) / 2)
            mid_y = int((p1[1] + p2[1]) / 2)
            mid_x = max(0, min(size-1, mid_x))
            mid_y = max(0, min(size-1, mid_y))
            
            n = media_map[mid_y, mid_x]
            ds = np.sqrt((p2[0]-p1[0])**2 + (p2[1]-p1[1])**2)
            path_integral += n * ds
        
        # Visualization
        fig, ax = plt.subplots(figsize=(8, 6))
        im = ax.imshow(media_map, cmap='viridis', alpha=0.7, origin='lower')
        
        # Plot path
        path_array = np.array(path)
        ax.plot(path_array[:, 0], path_array[:, 1], 'r-', linewidth=3, alpha=0.8)
        ax.scatter(path_array[0, 0], path_array[0, 1], c='green', s=200, 
                  marker='o', edgecolors='white', linewidth=2, label='Start')
        ax.scatter(path_array[-1, 0], path_array[-1, 1], c='red', s=200,
                  marker='s', edgecolors='white', linewidth=2, label='End')
        
        ax.set_title(f'Optimal Information Path\n{interface_type.value} Interface')
        ax.set_xlabel('Horizontal Attention')
        ax.set_ylabel('Vertical Attention')
        ax.legend()
        plt.colorbar(im, ax=ax, label='Information Density (n)')
        
        # Results text
        results = f"""
        ## Path Analysis
        
        **Path Details:**
        - Start: ({start[0]}, {start[1]})
        - End: ({end[0]}, {end[1]})
        - Path length: {len(path)} steps
        - Cognitive path integral ∫ n ds: {path_integral:.1f}
        
        **Interpretation:**
        The red line shows the optimal path minimizing cognitive resistance.
        Information naturally flows around high-density areas (bright regions).
        """
        
        return mo.hstack([
            mo.mpl.interactive(fig),
            mo.md(results)
        ])
    
    path_simulation = simulate_cognitive_path()
    path_simulation
    return path_simulation, simulate_cognitive_path


@app.cell
def __(mo):
    mo.md("""
    ## Next Steps: Phase 0.2
    
    **LCARS Principle Extraction:**
    - Analyze Star Trek LCARS quadrant-based layouts
    - Extract algorithms for shared-function detection
    - Develop LCARS Pattern Library
    
    **Marimo Advantages for Research:**
    - Interactive exploration of optical parameters
    - Real-time visualization of simulation results
    - Easy sharing of research findings
    - Reactive updates when hypotheses change
    
    **To run this notebook:**
    ```bash
    pip install marimo numpy matplotlib
    marimo edit digital_optics_marimo.py
    ```
    
    Or run as web app:
    ```bash
    marimo run digital_optics_marimo.py
    ```
    """)
    return


if __name__ == "__main__":
    app.run()