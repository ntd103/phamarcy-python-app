import PyInstaller.__main__
import os
import shutil

def build():
    # Lấy đường dẫn tuyệt đối của thư mục chứa script này
    base_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(base_dir)
    
    print(f"🚀 Bắt đầu quá trình build PharmacyApp tại: {base_dir}")
    
    # Dọn dẹp thư mục build cũ
    for folder in ["build", "dist"]:
        if os.path.exists(folder):
            try:
                shutil.rmtree(folder)
            except Exception:
                pass

    main_script = os.path.join(base_dir, 'main.py')
    if not os.path.exists(main_script):
        print(f"❌ Lỗi: Không tìm thấy file {main_script}")
        return

    excludes = [
        'tensorflow', 'torch', 'notebook', 'matplotlib', 'pandas', 
        'numpy', 'scipy', 'openpyxl'
    ]

    params = [
        main_script,
        '--name=PharmacyApp',
        '--onefile',
        '--windowed',
        '--noconfirm',
        f'--add-data={os.path.join(base_dir, "assets")};assets',
        '--clean',
    ]
    
    # Thêm các tham số exclude
    for lib in excludes:
        params.append(f'--exclude-module={lib}')

    try:
        PyInstaller.__main__.run(params)
        print("\n✅ Build thành công!")
        exe_path = os.path.join(base_dir, 'dist', 'PharmacyApp.exe')
        print(f"File exe nằm tại: {exe_path}")
    except Exception as e:
        print(f"\n❌ Build thất bại: {e}")

if __name__ == "__main__":
    build()
