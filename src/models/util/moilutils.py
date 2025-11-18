import numpy as np
import cv2


class MoilUtils:
    @staticmethod
    def _segments_from_edge(xs, ys, max_jump=10):
        """
        Split edge points into contiguous segments to avoid polygon "jumps".

        Args:
            xs, ys : 1D arrays of edge points (float)
            max_jump : maximum pixel distance between consecutive points
                       to still be considered part of the same segment

        Returns:
            list of (N_i,1,2) int32 arrays, one array per valid segment
        """
        pts = np.column_stack([xs, ys]).astype(np.float32)

        # A point is valid if it's finite and not equal to zero
        valid = np.isfinite(pts).all(axis=1) & (pts[:, 0] != 0) & (pts[:, 1] != 0)

        segs = []
        start = None
        prev = None
        for i, v in enumerate(valid):
            if not v:
                # Close the current segment if enough points exist
                if start is not None and i - start >= 2:
                    segs.append(pts[start:i].reshape(-1, 1, 2).astype(np.int32))
                start, prev = None, None
                continue

            if start is None:
                # Start a new segment
                start = i
                prev = pts[i]
                continue

            # Check if there is a large jump between consecutive points
            if np.linalg.norm(pts[i] - prev) > max_jump:
                # Close the previous segment
                if i - start >= 2:
                    segs.append(pts[start:i].reshape(-1, 1, 2).astype(np.int32))
                start = i  # Start a new segment at current point
            prev = pts[i]

        # Handle the last segment
        if start is not None and len(pts) - start >= 2:
            segs.append(pts[start:].reshape(-1, 1, 2).astype(np.int32))

        return segs

    @staticmethod
    def draw_polygon(image, mapX, mapY, is_fov=False, center_x=None, center_y=None):
        hi, wi = image.shape[:2]

        # Collect edge points (top, left, bottom, right)
        x1, y1, x2, y2, x3, y3, x4, y4 = [], [], [], [], [], [], [], []

        # Horizontal edges (top & bottom) – index along image width
        W = min(wi, mapX.shape[1])
        for x in range(W):
            x1.append(mapX[0, x])
            y1.append(mapY[0, x])  # top edge
            x3.append(mapX[-1, x])
            y3.append(mapY[-1, x])  # bottom edge

        # Vertical edges (left & right) – index along image height
        H = min(hi, mapX.shape[0])
        for y in range(H):
            x2.append(mapX[y, 0])
            y2.append(mapY[y, 0])  # left edge
            x4.append(mapX[y, -1])
            y4.append(mapY[y, -1])  # right edge

        # Dynamic line thickness depending on image width
        if wi > 1944:
            line = 10
        elif 1300 <= wi <= 1944:
            line = 6
        elif 800 <= wi < 1300:
            line = 3
        else:
            line = 5

        # If only FOV (for example: bottom edge only)
        if is_fov:
            segs = MoilUtils._segments_from_edge(np.array(x3), np.array(y3), max_jump=10)
            for seg in segs:
                cv2.polylines(image, [seg], False, (0, 255, 0), line, lineType=cv2.LINE_AA)
            return image

        # Draw all four edges, each split into segments if needed
        edges = [
            (np.array(x1), np.array(y1), (0, 0, 255)),  # top - red
            (np.array(x2), np.array(y2), (255, 0, 0)),  # left - blue
            (np.array(x3), np.array(y3), (0, 255, 0)),  # bottom - green
            (np.array(x4), np.array(y4), (0, 255, 0)),  # right - green
        ]
        for xs, ys, color in edges:
            segs = MoilUtils._segments_from_edge(xs, ys, max_jump=10)
            for seg in segs:
                cv2.polylines(image, [seg], False, color, line, lineType=cv2.LINE_AA)

        if center_x is not None and center_y is not None:
            image = MoilUtils.draw_center_point(image, x=center_x, y=center_y)
        return image

    @staticmethod
    def draw_center_point(image, x, y, color=(0, 0, 255)):
        """
        Draws a plus sign (+) at position (x, y).
        The size and thickness adjust dynamically based on the image dimensions.

        color : line color in (B, G, R)
        """
        h, w = image.shape[:2]

        # Plus sign size: 3% of the smaller image dimension
        size = int(min(w, h) * 0.03)

        # Line thickness: 0.3% of the smaller dimension (minimum thickness = 1)
        thickness = max(int(min(w, h) * 0.003), 2)

        # Horizontal line
        cv2.line(image, (x - size, y), (x + size, y), color, thickness)

        # Vertical line
        cv2.line(image, (x, y - size), (x, y + size), color, thickness)

        return image

    @staticmethod
    def draw_center_point_original(image, x, y, color=(0, 0, 255)):
        """
        Draws a small dot at the specified (x, y) coordinates.

        Parameters:
            image : The image on which the dot will be drawn.
            x, y  : Coordinates of the point to mark.
            color : Dot color in (B, G, R) format. Default is red.
        """
        h, w = image.shape[:2]

        # Line thickness: 0.3% of the smaller dimension (minimum thickness = 1)
        thickness = max(int(min(w, h) * 0.009), 1)

        # Dot
        cv2.circle(image, (x, y), radius=2, color=color, thickness=thickness)

        return image

    @staticmethod
    def rotate_image(src, angle, center=None, scale=1.0):
        """
        Return an image after rotation and scaling(not resizing).
        Args:
            src: input image
            angle: rotation angle
            center: coordinate of the rotation center. By default, it's the image center.
            scale: scaling factor

        Returns:

            rotated image

        - Example:

        .. code-block:: python

            image = mutils.rotate_image(image, 90, center=(20,25))
        """
        h, w = src.shape[:2]
        if center is None:
            center = (w / 2, h / 2)
        m = cv2.getRotationMatrix2D(center, angle, scale)
        rotated = cv2.warpAffine(src, m, (w, h))
        return rotated
