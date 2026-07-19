import os
import cv2
import json

def main():
    fruits_dir = r"D:\Workspace\Virtual-Game-Controller\game_assets\fruits"
    colors = {}
    
    print("Analyzing fruit image colors...")
    for i in range(1, 35):
        filename = f"fruit_{i:02d}.png"
        filepath = os.path.join(fruits_dir, filename)
        
        if not os.path.exists(filepath):
            continue
            
        img = cv2.imread(filepath, cv2.IMREAD_UNCHANGED)
        if img is None or img.shape[2] < 4:
            # Fallback color if no alpha
            colors[f"fruit_{i:02d}"] = {"r": 255, "g": 200, "b": 50}
            continue
            
        # Get pixels with alpha > 100
        alpha = img[:, :, 3]
        valid_pixels = img[alpha > 100]
        
        if len(valid_pixels) == 0:
            colors[f"fruit_{i:02d}"] = {"r": 255, "g": 200, "b": 50}
            continue
            
        # Calculate mean color (BGR)
        mean_bgr = valid_pixels[:, :3].mean(axis=0)
        
        # Convert to RGB int
        r = int(mean_bgr[2])
        g = int(mean_bgr[1])
        b = int(mean_bgr[0])
        
        # Boost saturation/vibrancy slightly for better juice particle visual impact
        # We can increase the distance from grey
        avg = (r + g + b) / 3
        r = min(255, max(0, int(avg + (r - avg) * 1.3)))
        g = min(255, max(0, int(avg + (g - avg) * 1.3)))
        b = min(255, max(0, int(avg + (b - avg) * 1.3)))
        
        colors[f"fruit_{i:02d}"] = {"r": r, "g": g, "b": b}
        print(f"Analyzed fruit_{i:02d}: RGB({r}, {g}, {b})")
        
    # Write colors mapping to a file or output
    dest_path = r"D:\Workspace\Virtual-Game-Controller\game_assets\fruit_colors.json"
    with open(dest_path, 'w') as f:
        json.dump(colors, f, indent=4)
    print(f"Saved color mapping to {dest_path}")

if __name__ == "__main__":
    main()
