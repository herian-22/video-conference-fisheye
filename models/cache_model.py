import os
import shutil


class CacheModel:

    def load_views_config(self):
        """Muat ulang konfigurasi views_config dari cache/views_config.json atau models/views_config.json jika cache tidak ditemukan."""

        # Path file untuk cache dan model
        cache_path = "cache/views_config.json"
        model_path = "models/views_config.json"

        # Jika file cache tidak ditemukan, salin dari model
        if not os.path.exists(cache_path):
            print("⚠️ File cache tidak ditemukan, menyalin dari model...")

            # Pastikan folder cache ada
            os.makedirs(os.path.dirname(cache_path), exist_ok=True)

            # Salin file dari model ke cache
            try:
                if os.path.exists(model_path):
                    shutil.copy(model_path, cache_path)
                    print("✅ File cache berhasil disalin dari model.")
                else:
                    print("❌ File model tidak ditemukan! Tidak bisa membuat cache.")
                    return None
            except Exception as e:
                print(f"❌ Terjadi kesalahan saat menyalin file: {e}")
                return None
        else:
            print("✅ File cache ditemukan dan sudah diperbarui.")

        return cache_path  # Optional: return the path or any specific data if needed

    def delete_cache(self):
        """Menghapus cache dari cache/views_config.json jika ada."""

        cache_path = "cache/views_config.json"

        # Periksa jika file cache ada dan hapus
        if os.path.exists(cache_path):
            try:
                os.remove(cache_path)
                print("✅ File cache berhasil dihapus.")
            except Exception as e:
                print(f"❌ Terjadi kesalahan saat menghapus cache: {e}")
        else:
            print("⚠️ Tidak ada cache yang ditemukan untuk dihapus.")

        # Panggil ulang fungsi load_views_config untuk memuat ulang cache setelah dihapus
        return self.load_views_config()  # Reload the cache after deleting
