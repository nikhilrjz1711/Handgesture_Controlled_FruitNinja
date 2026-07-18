import os
import urllib.request

def download_file(url, local_path):
    print(f"Downloading {url} to {local_path}...")
    try:
        urllib.request.urlretrieve(url, local_path)
        print("Success!")
    except Exception as e:
        print(f"Failed: {e}")

def main():
    dest_dir = "libs/mediapipe"
    os.makedirs(dest_dir, exist_ok=True)
    
    # UMD hands files
    version = "0.4.1646424915"
    base_url = f"https://cdn.jsdelivr.net/npm/@mediapipe/hands@{version}/"
    
    files = [
        "hands.js",
        "hands_solution_packed_assets_loader.js",
        "hands_solution_simd_wasm_bin.js",
        "hands.binarypb",
        "hands_solution_packed_assets.data",
        "hands_solution_simd_wasm_bin.wasm",
        "hand_landmark_full.tflite",
        "hand_landmark_lite.tflite"
    ]
    
    for f in files:
        url = base_url + f
        local_path = os.path.join(dest_dir, f)
        download_file(url, local_path)
        
    # Camera utils file
    camera_url = "https://cdn.jsdelivr.net/npm/@mediapipe/camera_utils/camera_utils.js"
    local_camera = os.path.join(dest_dir, "camera_utils.js")
    download_file(camera_url, local_camera)

if __name__ == "__main__":
    main()
