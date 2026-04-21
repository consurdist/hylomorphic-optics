#!/usr/bin/env python3
"""
Ray Tracing Visualization Demo
Show information propagation through complex interface boundaries.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Polygon
import matplotlib.animation as animation
from pathlib import Path
import sys
import os

# Add parent directory to path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

from digital_optics_simulator import (
    DigitalOpticsSimulator,
    InformationRay,
    InformationType
)


def create_complex_interface():
    """Create a complex interface with multiple media boundaries"""
    # Define media boundaries as (x, y, radius, medium1, medium2)
    boundaries = [
        # Main application regions
        (50, 50, 25, "text", "multimedia"),      # Central content area
        (20, 20, 15, "text", "text_icons"),      # Top-left navigation
        (80, 20, 12, "text", "ar_vr"),           # Top-right controls
        (20, 80, 10, "text", "expert"),          # Bottom-left expert panel
        (80, 80, 10, "text", "novice"),          # Bottom-right help panel
        
        # UI elements within regions
        (50, 30, 8, "multimedia", "text_icons"),   # Button in content area
        (65, 50, 6, "multimedia", "ar_vr"),        # Interactive element
        (35, 65, 5, "multimedia", "expert"),       # Advanced control
    ]
    
    return boundaries


def create_information_sources():
    """Create information rays from different sources"""
    rays = [
        # User inputs from different starting points
        InformationRay(
            origin=(10, 50),           # Left side input
            direction=np.radians(10),   # Slight upward angle
            intensity=0.9,
            information_type=InformationType.FUNCTIONAL,
            wavelength=0.45  # Blue
        ),
        InformationRay(
            origin=(90, 50),           # Right side input  
            direction=np.radians(170),  # Slight upward, leftward
            intensity=0.7,
            information_type=InformationType.AESTHETIC,
            wavelength=0.65  # Green
        ),
        InformationRay(
            origin=(50, 10),           # Bottom input
            direction=np.radians(80),   # Upward
            intensity=0.8,
            information_type=InformationType.ETHICAL,
            wavelength=0.55  # Yellow
        ),
        InformationRay(
            origin=(50, 90),           # Top input
            direction=np.radians(280),  # Downward, rightward
            intensity=0.6,
            information_type=InformationType.TEMPORAL,
            wavelength=0.75  # Red
        ),
        
        # Direct attention to center
        InformationRay(
            origin=(5, 5),             # Corner
            direction=np.radians(45),   # Diagonal to center
            intensity=0.85,
            information_type=InformationType.FUNCTIONAL,
            wavelength=0.5  # Cyan
        ),
    ]
    
    return rays


def simulate_ray_tracing_animated(simulator, boundaries, rays, max_frames=100):
    """Simulate ray tracing with animation frames.
    
    Fixed version: tracks which specific boundary each ray is inside
    to prevent spurious crossings from toggling at boundary edges.
    """
    
    color_map = {
        InformationType.FUNCTIONAL: 'blue',
        InformationType.AESTHETIC: 'green', 
        InformationType.ETHICAL: 'gold',
        InformationType.TEMPORAL: 'red'
    }
    
    # Initialize animation data
    animation_data = {
        'rays': [],
        'paths': [],
        'current_positions': [],
        'current_directions': [],
        'current_media': ['text'] * len(rays),
        'inside_boundaries': [set() for _ in range(len(rays))],  # Track which boundaries ray is inside
        'finished': [False] * len(rays),
        'boundary_crossings': [0] * len(rays),
        'total_internal_reflections': [0] * len(rays)
    }
    
    # Determine which boundaries each ray starts inside
    for i, ray in enumerate(rays):
        pos = np.array(ray.origin, dtype=float)
        for b_idx, (bx, by, radius, m1, m2) in enumerate(boundaries):
            if np.linalg.norm(pos - np.array([bx, by])) < radius:
                animation_data['inside_boundaries'][i].add(b_idx)
                animation_data['current_media'][i] = m2  # Inside = second medium
    
    # Copy initial ray states
    for ray in rays:
        animation_data['rays'].append(ray)
        animation_data['paths'].append([ray.origin])
        animation_data['current_positions'].append(np.array(ray.origin, dtype=float))
        animation_data['current_directions'].append(ray.direction)
    
    # Generate frames
    frames = []
    for frame_idx in range(max_frames):
        frame_data = {
            'frame': frame_idx,
            'ray_positions': [],
            'ray_paths': [],
            'events': []
        }
        
        all_finished = True
        
        for i in range(len(rays)):
            if animation_data['finished'][i]:
                frame_data['ray_positions'].append(tuple(animation_data['current_positions'][i]))
                frame_data['ray_paths'].append(animation_data['paths'][i].copy())
                continue
            
            # Move ray
            step_size = 2.0
            current_pos = animation_data['current_positions'][i]
            current_dir = animation_data['current_directions'][i]
            
            new_pos = current_pos + np.array([
                step_size * np.cos(current_dir),
                step_size * np.sin(current_dir)
            ])
            
            # Check boundary crossings using proper inside/outside tracking
            hit_boundary = False
            currently_inside = animation_data['inside_boundaries'][i]
            
            for b_idx, (bx, by, radius, m1, m2) in enumerate(boundaries):
                center = np.array([bx, by])
                was_inside = b_idx in currently_inside
                is_inside = np.linalg.norm(new_pos - center) < radius
                
                if was_inside and not is_inside:
                    # EXITING boundary: was inside, now outside
                    hit_boundary = True
                    currently_inside.discard(b_idx)
                    
                    # We were in m2, now going to m1
                    n2 = simulator.media[m2].base_refractive_index
                    n1 = simulator.media[m1].base_refractive_index
                    
                    # Calculate intersection point
                    # Ray from current_pos to new_pos crosses circle at radius r
                    d = new_pos - current_pos
                    f = current_pos - center
                    a = np.dot(d, d)
                    b = 2 * np.dot(f, d)
                    c = np.dot(f, f) - radius * radius
                    discriminant = b * b - 4 * a * c
                    
                    if discriminant >= 0:
                        # Find the exit point (the t value closer to 1.0)
                        t = (-b + np.sqrt(discriminant)) / (2 * a)
                        t = min(max(t, 0), 1)
                        intersection = tuple(current_pos + t * d)
                    else:
                        intersection = tuple(current_pos)
                    
                    # Surface normal at exit (pointing inward toward center)
                    normal = center - np.array(intersection)
                    normal_norm = np.linalg.norm(normal)
                    if normal_norm > 0:
                        normal = normal / normal_norm
                    
                    # Incidence angle (angle between ray direction and normal)
                    ray_dir_unit = d / np.linalg.norm(d) if np.linalg.norm(d) > 0 else np.array([np.cos(current_dir), np.sin(current_dir)])
                    # The ray is exiting, so we flip the normal for incidence calculation
                    normal_outward = -normal
                    cos_incidence = -np.dot(ray_dir_unit, normal_outward)
                    cos_incidence = np.clip(cos_incidence, -1, 1)
                    incidence_angle = np.arccos(abs(cos_incidence))
                    
                    # Apply Snell's Law (m2 -> m1)
                    refraction_angle = simulator.snells_law(n2, n1, incidence_angle)
                    
                    if refraction_angle is None:
                        # Total internal reflection - bounce back
                        animation_data['total_internal_reflections'][i] += 1
                        # Reflect: d' = d - 2(d.n)n
                        reflect_dir = ray_dir_unit - 2 * np.dot(ray_dir_unit, normal) * normal
                        new_dir = np.arctan2(reflect_dir[1], reflect_dir[0])
                        currently_inside.add(b_idx)  # Stay inside since reflected
                        frame_data['events'].append({
                            'type': 'reflection',
                            'ray_idx': i,
                            'position': intersection,
                            'boundary': (bx, by, radius, m1, m2)
                        })
                    else:
                        # Refraction - exit the boundary
                        # New direction using Snell's law in vector form
                        sin_refraction = np.sin(refraction_angle)
                        cos_refraction = np.cos(refraction_angle)
                        # Refracted direction component along normal + along surface
                        refract_dir = sin_refraction * normal + cos_refraction * (ray_dir_unit - np.dot(ray_dir_unit, normal) * normal) / max(abs(np.linalg.norm(ray_dir_unit - np.dot(ray_dir_unit, normal) * normal)), 1e-10)
                        # Normalize - but actually we need to be more careful
                        # Let's use the simpler approach: new_dir = normal_angle + refraction_angle
                        normal_angle = np.arctan2(normal[1], normal[0])
                        # The refracted ray bends AWAY from normal when exiting (n2 > n1 means toward)
                        new_dir = normal_angle + np.pi + refraction_angle * np.sign(np.dot(ray_dir_unit, normal))
                        animation_data['current_media'][i] = m1
                        frame_data['events'].append({
                            'type': 'refraction',
                            'ray_idx': i,
                            'position': intersection,
                            'from_medium': m2,
                            'to_medium': m1,
                            'incidence_angle': incidence_angle,
                            'refraction_angle': refraction_angle
                        })
                    
                    animation_data['current_directions'][i] = new_dir
                    animation_data['paths'][i].append(intersection)
                    animation_data['boundary_crossings'][i] += 1
                    hit_boundary = True
                    new_pos = np.array(intersection) + np.array([step_size * 0.5 * np.cos(new_dir), step_size * 0.5 * np.sin(new_dir)])
                    break
                    
                elif not was_inside and is_inside:
                    # ENTERING boundary: was outside, now inside
                    hit_boundary = True
                    currently_inside.add(b_idx)
                    
                    # We were in m1, now going to m2
                    n1 = simulator.media[m1].base_refractive_index
                    n2 = simulator.media[m2].base_refractive_index
                    
                    # Calculate intersection point
                    d = new_pos - current_pos
                    f = current_pos - center
                    a = np.dot(d, d)
                    b = 2 * np.dot(f, d)
                    c = np.dot(f, f) - radius * radius
                    discriminant = b * b - 4 * a * c
                    
                    if discriminant >= 0:
                        t = (-b - np.sqrt(discriminant)) / (2 * a)
                        t = min(max(t, 0), 1)
                        intersection = tuple(current_pos + t * d)
                    else:
                        intersection = tuple(current_pos)
                    
                    # Surface normal at entry (pointing inward toward center)
                    normal = center - np.array(intersection)
                    normal_norm = np.linalg.norm(normal)
                    if normal_norm > 0:
                        normal = normal / normal_norm
                    
                    # Incidence angle
                    ray_dir_unit = d / np.linalg.norm(d) if np.linalg.norm(d) > 0 else np.array([np.cos(current_dir), np.sin(current_dir)])
                    cos_incidence = np.dot(ray_dir_unit, normal)
                    cos_incidence = np.clip(cos_incidence, -1, 1)
                    incidence_angle = np.arccos(abs(cos_incidence))
                    
                    # Apply Snell's Law (m1 -> m2)
                    refraction_angle = simulator.snells_law(n1, n2, incidence_angle)
                    
                    if refraction_angle is None:
                        # Total internal reflection at entry (unusual but handle it)
                        animation_data['total_internal_reflections'][i] += 1
                        reflect_dir = ray_dir_unit - 2 * np.dot(ray_dir_unit, normal) * normal
                        new_dir = np.arctan2(reflect_dir[1], reflect_dir[0])
                        currently_inside.discard(b_idx)  # Stay outside
                        frame_data['events'].append({
                            'type': 'reflection',
                            'ray_idx': i,
                            'position': intersection,
                            'boundary': (bx, by, radius, m1, m2)
                        })
                    else:
                        # Refraction - enter the boundary
                        normal_angle = np.arctan2(normal[1], normal[0])
                        new_dir = normal_angle + refraction_angle * np.sign(np.dot(ray_dir_unit, np.array([-normal[1], normal[0]])))
                        animation_data['current_media'][i] = m2
                        frame_data['events'].append({
                            'type': 'refraction',
                            'ray_idx': i,
                            'position': intersection,
                            'from_medium': m1,
                            'to_medium': m2,
                            'incidence_angle': incidence_angle,
                            'refraction_angle': refraction_angle
                        })
                    
                    animation_data['current_directions'][i] = new_dir
                    animation_data['paths'][i].append(intersection)
                    animation_data['boundary_crossings'][i] += 1
                    hit_boundary = True
                    new_pos = np.array(intersection) + np.array([step_size * 0.5 * np.cos(new_dir), step_size * 0.5 * np.sin(new_dir)])
                    break
            
            if not hit_boundary:
                animation_data['paths'][i].append(tuple(new_pos))
            
            animation_data['current_positions'][i] = new_pos
            
            # Check if ray left the area
            x, y = new_pos
            exit_margin = 20
            if x < -exit_margin or x > 100 + exit_margin or y < -exit_margin or y > 100 + exit_margin:
                animation_data['finished'][i] = True
                frame_data['events'].append({
                    'type': 'exit',
                    'ray_idx': i,
                    'position': tuple(new_pos)
                })
            else:
                all_finished = False
            
            frame_data['ray_positions'].append(tuple(new_pos))
            frame_data['ray_paths'].append(animation_data['paths'][i].copy())
        
        frames.append(frame_data)
        
        if all_finished:
            break
    
    return frames, animation_data


def create_animation(frames, boundaries, rays, animation_data):
    """Create animated visualization"""
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # Color maps
    ray_colors = []
    for ray in rays:
        if ray.information_type == InformationType.FUNCTIONAL:
            ray_colors.append('blue')
        elif ray.information_type == InformationType.AESTHETIC:
            ray_colors.append('green')
        elif ray.information_type == InformationType.ETHICAL:
            ray_colors.append('gold')
        else:  # TEMPORAL
            ray_colors.append('red')
    
    # Plot 1: Main animation
    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 100)
    ax1.set_xlabel('Horizontal Attention Space')
    ax1.set_ylabel('Vertical Attention Space')
    ax1.set_title('Information Ray Tracing - Live Simulation')
    ax1.grid(True, alpha=0.3)
    
    # Draw boundaries
    boundary_patches = []
    for bx, by, radius, m1, m2 in boundaries:
        circle = Circle((bx, by), radius, 
                       fill=False, 
                       linestyle='--',
                       alpha=0.5,
                       linewidth=2,
                       edgecolor='gray')
        ax1.add_patch(circle)
        boundary_patches.append(circle)
        
        # Label
        ax1.text(bx, by, f"{m1}→{m2}", 
                ha='center', va='center',
                fontsize=8,
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7))
    
    # Create ray artists
    ray_dots = []
    ray_lines = []
    for i in range(len(rays)):
        dot, = ax1.plot([], [], 'o', color=ray_colors[i], markersize=10, alpha=0.8)
        line, = ax1.plot([], [], '-', color=ray_colors[i], linewidth=2, alpha=0.6)
        ray_dots.append(dot)
        ray_lines.append(line)
    
    # Event markers
    event_refraction = ax1.plot([], [], 'x', color='cyan', markersize=12, alpha=0)[0]
    event_reflection = ax1.plot([], [], '*', color='magenta', markersize=12, alpha=0)[0]
    event_exit = ax1.plot([], [], 's', color='black', markersize=10, alpha=0)[0]
    
    # Plot 2: Statistics
    ax2.set_xlim(0, len(frames))
    ax2.set_ylim(0, max(len(rays) * 2, 10))
    ax2.set_xlabel('Time Step')
    ax2.set_ylabel('Count')
    ax2.set_title('Simulation Statistics')
    ax2.grid(True, alpha=0.3)
    
    # Statistics lines
    stat_boundaries, = ax2.plot([], [], 'b-', label='Boundary Crossings', linewidth=2)
    stat_reflections, = ax2.plot([], [], 'r-', label='Total Reflections', linewidth=2)
    stat_active, = ax2.plot([], [], 'g-', label='Active Rays', linewidth=2)
    ax2.legend(loc='upper left')
    
    # Animation initialization
    def init():
        for dot in ray_dots:
            dot.set_data([], [])
        for line in ray_lines:
            line.set_data([], [])
        
        event_refraction.set_data([], [])
        event_reflection.set_data([], [])
        event_exit.set_data([], [])
        
        stat_boundaries.set_data([], [])
        stat_reflections.set_data([], [])
        stat_active.set_data([], [])
        
        return ray_dots + ray_lines + [event_refraction, event_reflection, event_exit, 
                                      stat_boundaries, stat_reflections, stat_active]
    
    # Animation update
    def update(frame_idx):
        frame = frames[frame_idx]
        
        # Update ray positions and paths
        refraction_points = []
        reflection_points = []
        exit_points = []
        
        for i in range(len(rays)):
            if frame_idx < len(frame['ray_positions']):
                pos = frame['ray_positions'][i]
                ray_dots[i].set_data([pos[0]], [pos[1]])
                
                # Update path
                path = frame['ray_paths'][i]
                if len(path) > 1:
                    x_vals = [p[0] for p in path]
                    y_vals = [p[1] for p in path]
                    ray_lines[i].set_data(x_vals, y_vals)
        
        # Process events
        for event in frame['events']:
            pos = event['position']
            if event['type'] == 'refraction':
                refraction_points.append(pos)
            elif event['type'] == 'reflection':
                reflection_points.append(pos)
            elif event['type'] == 'exit':
                exit_points.append(pos)
        
        # Update event markers
        if refraction_points:
            x_vals, y_vals = zip(*refraction_points)
            event_refraction.set_data(x_vals, y_vals)
            event_refraction.set_alpha(0.8)
        else:
            event_refraction.set_alpha(0)
        
        if reflection_points:
            x_vals, y_vals = zip(*reflection_points)
            event_reflection.set_data(x_vals, y_vals)
            event_reflection.set_alpha(0.8)
        else:
            event_reflection.set_alpha(0)
        
        if exit_points:
            x_vals, y_vals = zip(*exit_points)
            event_exit.set_data(x_vals, y_vals)
            event_exit.set_alpha(0.8)
        else:
            event_exit.set_alpha(0)
        
        # Update statistics
        boundary_counts = []
        reflection_counts = []
        active_counts = []
        
        for f_idx in range(frame_idx + 1):
            frame_data = frames[f_idx]
            # Count active rays (not finished)
            active = sum(1 for i in range(len(rays)) 
                        if f_idx < len(frame_data['ray_positions']))
            active_counts.append(active)
            
            # Count events in this frame
            boundaries_in_frame = sum(1 for e in frame_data['events'] 
                                     if e['type'] in ['refraction', 'reflection'])
            reflections_in_frame = sum(1 for e in frame_data['events'] 
                                      if e['type'] == 'reflection')
            
            boundary_counts.append(boundaries_in_frame)
            reflection_counts.append(reflections_in_frame)
        
        # Cumulative statistics
        cum_boundaries = np.cumsum(boundary_counts)
        cum_reflections = np.cumsum(reflection_counts)
        
        x_vals = list(range(frame_idx + 1))
        stat_boundaries.set_data(x_vals, cum_boundaries)
        stat_reflections.set_data(x_vals, cum_reflections)
        stat_active.set_data(x_vals, active_counts)
        
        # Update title with frame info
        ax1.set_title(f'Information Ray Tracing - Frame {frame_idx+1}/{len(frames)}')
        
        return ray_dots + ray_lines + [event_refraction, event_reflection, event_exit,
                                      stat_boundaries, stat_reflections, stat_active]
    
    # Create animation
    # Using blit=False for consistent frame sizes in GIF output
    # blit=True can cause frames with different dimensions
    anim = animation.FuncAnimation(fig, update, frames=len(frames),
                                 init_func=init, blit=False, interval=100, repeat=False)
    
    return fig, anim


def generate_simulation_report(frames, animation_data, rays):
    """Generate detailed simulation report"""
    report = "=" * 70 + "\n"
    report += "RAY TRACING SIMULATION REPORT\n"
    report += "Digital Optics Framework\n"
    report += "=" * 70 + "\n\n"
    
    report += f"Simulation Summary:\n"
    report += f"- Total frames: {len(frames)}\n"
    report += f"- Number of rays: {len(rays)}\n"
    report += f"- Boundary regions: {len(create_complex_interface())}\n\n"
    
    report += "Ray-by-Ray Analysis:\n"
    report += "-" * 50 + "\n"
    
    total_boundaries = 0
    total_reflections = 0
    
    for i, ray in enumerate(rays):
        crossings = animation_data['boundary_crossings'][i]
        reflections = animation_data['total_internal_reflections'][i]
        finished = animation_data['finished'][i]
        final_pos = animation_data['current_positions'][i]
        
        total_boundaries += crossings
        total_reflections += reflections
        
        report += f"Ray {i+1} ({ray.information_type.value}):\n"
        report += f"  • Start: {ray.origin}\n"
        report += f"  • Direction: {np.degrees(ray.direction):.1f}°\n"
        report += f"  • Intensity: {ray.intensity:.2f}\n"
        report += f"  • Wavelength: {ray.wavelength:.2f}\n"
        report += f"  • Boundary crossings: {crossings}\n"
        report += f"  • Total internal reflections: {reflections}\n"
        report += f"  • Final position: ({final_pos[0]:.1f}, {final_pos[1]:.1f})\n"
        report += f"  • Status: {'Finished' if finished else 'In progress'}\n\n"
    
    report += "Simulation Statistics:\n"
    report += "-" * 50 + "\n"
    report += f"Total boundary crossings: {total_boundaries}\n"
    report += f"Total internal reflections: {total_reflections}\n"
    report += f"Average crossings per ray: {total_boundaries/len(rays):.1f}\n"
    report += f"Reflection rate: {total_reflections/max(total_boundaries, 1)*100:.1f}%\n\n"
    
    report += "Optical Insights:\n"
    report += "-" * 50 + "\n"
    report += "1. Information flow is significantly affected by interface boundaries\n"
    report += "2. Different information types may follow different paths\n"
    report += "3. Total internal reflection indicates poorly connected interface regions\n"
    report += "4. Multiple boundary crossings can scatter or focus information\n"
    report += "5. Ray tracing helps identify potential cognitive 'dead zones'\n"
    
    return report


def main():
    """Run ray tracing demo"""
    print("Ray Tracing Visualization Demo")
    print("=" * 70)
    
    # Initialize simulator
    simulator = DigitalOpticsSimulator()
    
    # Create interface and rays
    boundaries = create_complex_interface()
    rays = create_information_sources()
    
    print(f"Created interface with {len(boundaries)} boundary regions")
    print(f"Simulating {len(rays)} information rays")
    
    # Run simulation
    print("\nRunning ray tracing simulation...")
    frames, animation_data = simulate_ray_tracing_animated(
        simulator, boundaries, rays, max_frames=150
    )
    
    print(f"Simulation completed: {len(frames)} frames")
    
    # Create animation
    print("\nCreating animation...")
    fig, anim = create_animation(frames, boundaries, rays, animation_data)
    
    # Generate report
    report = generate_simulation_report(frames, animation_data, rays)
    
    # Save results with timestamp to preserve experimental data
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    script_dir = Path(__file__).parent
    output_dir = script_dir.parent / "output" / f"ray_tracing_{timestamp}"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Output directory: {output_dir}")
    print(f"Timestamp: {timestamp}")
    
    # Save animation with timestamped filename
    anim_filename = f"ray_tracing_animation_{timestamp}.gif"
    anim_path = output_dir / anim_filename
    print(f"\nSaving animation to: {anim_path}")
    
    try:
        anim.save(anim_path, writer='pillow', fps=10, dpi=100)
        print("✓ Animation saved successfully")
    except Exception as e:
        print(f"⚠ Could not save animation: {e}")
        print("Saving static visualization instead...")
        # Save final frame as static image
        static_filename = f"ray_tracing_final_{timestamp}.png"
        fig.savefig(output_dir / static_filename, dpi=150, bbox_inches='tight')
    
    # Save report
    report_filename = f"simulation_report_{timestamp}.txt"
    report_path = output_dir / report_filename
    with open(report_path, "w") as f:
        f.write(report)
    
    print(f"✓ Report saved: {report_path}")
    
    # Save simulation data
    import json
    import numpy as np
    
    class NumpyEncoder(json.JSONEncoder):
        def default(self, obj):
            if isinstance(obj, np.ndarray):
                return obj.tolist()
            if isinstance(obj, np.float32):
                return float(obj)
            if isinstance(obj, np.float64):
                return float(obj)
            if isinstance(obj, np.int32):
                return int(obj)
            if isinstance(obj, np.int64):
                return int(obj)
            return super().default(obj)
    
    simulation_data = {
        "timestamp": timestamp,
        "frames_simulated": len(frames),
        "frames": frames[:10],  # Save first 10 frames for brevity
        "animation_data": {
            "boundary_crossings": animation_data["boundary_crossings"],
            "total_internal_reflections": animation_data["total_internal_reflections"],
            "finished": animation_data["finished"]
        },
        "rays": [
            {
                "origin": ray.origin,
                "direction": float(ray.direction),
                "intensity": ray.intensity,
                "information_type": ray.information_type.value,
                "wavelength": ray.wavelength
            }
            for ray in rays
        ],
        "boundaries": boundaries,
        "simulation_parameters": {
            "max_frames": 150,
            "blit_setting": "False",
            "fps": 10,
            "fix_applied": "blit=False for consistent GIF frame sizes"
        }
    }
    
    data_filename = f"simulation_data_{timestamp}.json"
    data_path = output_dir / data_filename
    with open(data_path, "w") as f:
        json.dump(simulation_data, f, cls=NumpyEncoder, indent=2)
    
    print(f"✓ Simulation data saved: {data_path}")
    
    # Print summary
    print("\n" + "=" * 70)
    print("SIMULATION COMPLETE")
    print("=" * 70)
    print(f"Timestamp: {timestamp}")
    print(f"Output directory: {output_dir}")
    print(f"Total boundary crossings: {sum(animation_data['boundary_crossings'])}")
    print(f"Total internal reflections: {sum(animation_data['total_internal_reflections'])}")
    print(f"Frames simulated: {len(frames)}")
    print(f"Animation: {anim_filename}")
    print(f"Data: {data_filename}")
    print(f"Report: {report_filename}")
    
    # Show the plot
    plt.tight_layout()
    plt.show()
    
    return True


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)