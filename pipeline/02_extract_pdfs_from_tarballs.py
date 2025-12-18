import os
import tarfile

# Generic project/topic name (can be overridden via TEMA env var)
TEMA = os.getenv("TEMA", "projeto_base")

INPUT_DIR = f"{TEMA}/tarballs"
OUTPUT_DIR = f"{TEMA}/pdfs_extraidos"
VALID_EXTENSIONS = [".pdf"]


def extract_pdfs_from_tar(tar_path: str, output_root: str) -> None:
    try:
        with tarfile.open(tar_path, "r:gz") as tar:
            pdf_members = [
                m
                for m in tar.getmembers()
                if any(m.name.lower().endswith(ext) for ext in VALID_EXTENSIONS)
            ]
            if not pdf_members:
                print(f"⚠️  No PDF found in {tar_path}")
                return

            folder_name = os.path.splitext(os.path.basename(tar_path))[0]
            dest_dir = os.path.join(output_root, folder_name)
            os.makedirs(dest_dir, exist_ok=True)

            for member in pdf_members:
                filename = os.path.basename(member.name)
                final_path = os.path.join(dest_dir, filename)
                with open(final_path, "wb") as f_out, tar.extractfile(member) as f_in:
                    if f_in:
                        f_out.write(f_in.read())
                        print(f"✅ Extracted: {final_path}")
    except Exception as e:
        print(f"❌ Error extracting {tar_path}: {e}")


def process_all_tarballs(input_dir: str, output_dir: str) -> None:
    os.makedirs(output_dir, exist_ok=True)
    tar_files = [f for f in os.listdir(input_dir) if f.endswith(".tar.gz")]

    for filename in tar_files:
        tar_path = os.path.join(input_dir, filename)
        extract_pdfs_from_tar(tar_path, output_dir)


if __name__ == "__main__":
    print("📦 Starting PDF extraction from tarballs...")
    process_all_tarballs(INPUT_DIR, OUTPUT_DIR)
    print("🏁 PDF extraction finished.")


