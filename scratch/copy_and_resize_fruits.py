import os
import cv2

def main():
    src_dir = r"D:\Workspace\Virtual-Game-Controller\34 v6.1 Fruits 1024x1024"
    dest_dir = r"D:\Workspace\Virtual-Game-Controller\game_assets\fruits"
    os.makedirs(dest_dir, exist_ok=True)
    
    print("Processing and resizing fruit images...")
    for i in range(1, 35):
        filename = f"f {i:02d}.png"
        src_path = os.path.join(src_dir, filename)
        
        if not os.path.exists(src_path):
            print(f"Warning: {src_path} does not exist.")
            continue
            
        # Read with alpha channel
        img = cv2.imread(src_path, cv2.IMREAD_UNCHANGED)
        if img is None:
            print(f"Error reading {filename}")
            continue
            
        # Resize to 160x160 (perfect balance of high detail and smooth web performance)
        resized_img = cv2.resize(img, (160, 160), interpolation=cv2.INTER_AREA)
        
        dest_filename = f"fruit_{i:02d}.png"
        dest_path = os.path.join(dest_dir, dest_filename)
        cv2.imwrite(dest_path, resized_img)
        print(f"Processed: {filename} -> {dest_filename}")

if __name__ == "__main__":
    main()
