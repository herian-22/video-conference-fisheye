import numpy as np
import cv2

class MoilUtils:
    @staticmethod
    def draw_polygon(image, mapX, mapY, is_fov=False):
        """
        Return image with a drawn polygon indicating the remapped area given an anypoint map pair.

        Args:
            image: input image
            map_x: anypoint mapX
            map_y: anypoint mapY
            is_fov: boolean to indicate if drawing FOV polygon

        Returns:
            image with a polygon
        """
        hi, wi = image.shape[:2]
        x1, y1, x2, y2, x3, y3, x4, y4 = [], [], [], [], [], [], [], []

        for x in range(wi):
            if x < len(mapX[0]) and mapX[0, x] != 0 and mapY[0, x] != 0:
                x1.append(mapX[0, x])
                y1.append(mapY[0, x])

            if x < len(mapX[0]) and mapY[-1, x] != 0 and mapX[-1, x] != 0:
                x3.append(mapX[-1, x])
                y3.append(mapY[-1, x])

        for y in range(hi):
            if y < len(mapX[:, 0]) and mapY[y, 0] != 0 and mapX[y, 0] != 0:
                x2.append(mapX[y, 0])
                y2.append(mapY[y, 0])

            if y < len(mapX[:, 0]) and mapX[y, -1] != 0 and mapY[y, -1] != 0:
                x4.append(mapX[y, -1])
                y4.append(mapY[y, -1])

        if is_fov:
            r = np.array([x3, y3])
            points3 = r.T.reshape((-1, 1, 2))

            # Draw polyline on original image
            cv2.polylines(image, np.int32([points3]), False, (0, 255, 0), 10)
            return image

        else:
            p = np.array([x1, y1])
            q = np.array([x2, y2])
            r = np.array([x3, y3])
            s = np.array([x4, y4])
            points = p.T.reshape((-1, 1, 2))
            points2 = q.T.reshape((-1, 1, 2))
            points3 = r.T.reshape((-1, 1, 2))
            points4 = s.T.reshape((-1, 1, 2))

            # Draw polyline on original image
            if wi > 1944:
                line = 10

            elif 1300 <= wi <= 1944:
                line = 6

            elif 800 <= wi < 1300:
                line = 3

            else:
                line = 5

            cv2.polylines(image, np.int32([points]), False, (0, 0, 255), line)
            cv2.polylines(image, np.int32([points2]), False, (255, 0, 0), line)
            cv2.polylines(image, np.int32([points3]), False, (0, 255, 0), line)
            cv2.polylines(image, np.int32([points4]), False, (0, 255, 0), line)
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