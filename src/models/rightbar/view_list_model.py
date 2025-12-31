import re
from PySide6.QtCore import QObject


class ViewListModel(QObject):
    """
    Manage raw data and filtering logic for list views.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self._available_views = [
            {"name": "View 1", "id": 1},
            {"name": "View 2", "id": 2},
            {"name": "View 3", "id": 3},
            {"name": "View 4", "id": 4},
            {"name": "View 6", "id": 6},
            {"name": "View 8", "id": 8},
            {"name": "View 9", "id": 9}
        ]

        self._limit_mapping = {
            "View Limit 2": 2,
            "View Limit 3": 3,
            "View Limit 4": 4,
            "View Limit 6": 6,
            "View Limit 8": 8,
            "View Limit 9": 9,
        }

        self._current_limit_count = self._limit_mapping.get("View Limit 3")

    @property
    def limit_texts(self):
        """Returns a list of limit texts for a ComboBox."""
        return list(self._limit_mapping.keys())

    @property
    def current_limit_text(self):
        """Returns the limit text corresponding to the current limit count."""
        for text, count in self._limit_mapping.items():
            if count == self._current_limit_count:
                return text
        return "View Limit 9"

    def get_limit_count_by_text(self, limit_text: str) -> int:
        """
        Gets the limit integer value based on the text (key) from the dropdown.
        (e.g., "View Limit 6" -> 6)
        """
        return self._limit_mapping.get(limit_text, 9)

    def set_limit_by_text(self, limit_text: str):
        """
            Sets the view limit based on the ComboBox text.
            Returns True if the limit is changed, False otherwise.
        """
        new_limit = self._limit_mapping.get(limit_text, 9)

        if new_limit != self._current_limit_count:
            self._current_limit_count = new_limit
            return True
        return False

    def get_filtered_views(self):
        """Returns a list of views filtered by limit with the correct ID order."""
        limit = self._current_limit_count

        # 1. Create a mapping for quick access to available views based on ID.
        available_map = {view["id"]: view["name"] for view in self._available_views}
        final_views = []

        # 2. Iterate from ID 1 to the selected Limit
        for i in range(1, limit + 1):
            view_id = i
            if view_id in available_map:
                # If ID is available (eg: View 1, 2, 3, 4, 6, 8, 9)
                view_name = available_map[view_id]
            else:
                # If ID is not available in data (eg: View 5, 7)
                view_name = f"View {view_id}"

            # Tambahkan ke daftar akhir
            final_views.append({
                "name": view_name,
                "id": view_id
            })

        return final_views
    
    def get_limit_count_by_text(self, text: str) -> int:
        match = re.search(r'\d+', text)
        if match:
            return int(match.group())
        return 1  # Default jika tidak ditemukan