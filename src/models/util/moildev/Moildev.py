import math
import json
import platform

import cv2
import numpy as np
import os
import sys
import warnings

sys.path.append(os.path.dirname(__file__))
from .dll import MoilCV

try:
    from .dll import MoilCL
except ImportError:
    has_moilcl = False
    print("MoilCL library not found.")
else:
    has_moilcl = True

class Moildev(object):
    def __init__(self, file_camera_parameter=None, camera_type=None, resolution_ratio=1, **kwarg):
        """
           Initializes the Moildev object and sets up the camera parameters.

           The camera parameters must be configured at the start of the program.
           These parameters are the result of the MOIL laboratory's camera calibration.

           Args:
               file_camera_parameter (str, optional): Path to the *.json file containing the camera parameters.
               camera_type (str, optional): The name of the camera type used (use if passing parameters via a *.json file).
               resolution_ratio (float, optional): The ratio for resizing the image resolution. Defaults to 1.
               camera_name (str, optional): The name of the camera used.
               camera_fov (float, optional): Camera field of view (FOV).
               sensor_width (float, optional): Size of the sensor width.
               sensor_height (float, optional): Size of the sensor height.
               icx (float, optional): Center image in the x-axis.
               icy (float, optional): Center image in the y-axis.
               ratio (float, optional): The value of the ratio image.
               image_width (int, optional): The width of the image.
               image_height (int, optional): The height of the image.
               calibration_ratio (float, optional): The value of the calibration ratio.
               parameter_0 .. parameter_5 (float, optional): Intrinsic fisheye camera parameters obtained from calibration.

           .. code-block:: markdown

               For more details, please refer to https://github.com/perseverance-tech-tw/moildev
           """
        super(Moildev, self).__init__()
        self.__alpha_to_rho_table = []
        self.__rho_to_alpha_table = []

        self._image_resolution_ratio = resolution_ratio
        self.__camera_name = None
        self.__camera_fov = None
        self.__sensor_width = None
        self.__sensor_height = None
        self.__icx = None
        self.__icy = None
        self.__ratio = None
        self.__image_width = None
        self.__image_height = None
        self.__calibration_ratio = None
        self.__parameter_0 = None
        self.__parameter_1 = None
        self.__parameter_2 = None
        self.__parameter_3 = None
        self.__parameter_4 = None
        self.__parameter_5 = None
        self.__beta_recenter = None

        if file_camera_parameter is None:
            if kwarg == {}:
                print("Pass the argument with camera parameter file with json extension (*.json),\n"
                      "see detail documentation here https://github.com/perseverance-tech-tw/moildev")

            else:
                for key, value in kwarg.items():
                    if key == "camera_name":
                        self.__camera_name = value
                    elif key == "camera_fov":
                        self.__camera_fov = value
                    elif key == "sensor_width":
                        self.__sensor_width = value
                    elif key == "sensor_height":
                        self.__sensor_height = value
                    elif key == "icx":
                        self.__icx = int(value * self._image_resolution_ratio)
                    elif key == "icy":
                        self.__icy = int(value * self._image_resolution_ratio)
                    elif key == "ratio":
                        self.__ratio = value
                    elif key == "image_width":
                        self.__image_width = int(value * self._image_resolution_ratio)
                    elif key == "image_height":
                        self.__image_height = int(value * self._image_resolution_ratio)
                    elif key == "calibration_ratio":
                        self.__calibration_ratio = value
                    elif key == "parameter_0":
                        self.__parameter_0 = value * self._image_resolution_ratio
                    elif key == "parameter_1":
                        self.__parameter_1 = value * self._image_resolution_ratio
                    elif key == "parameter_2":
                        self.__parameter_2 = value * self._image_resolution_ratio
                    elif key == "parameter_3":
                        self.__parameter_3 = value * self._image_resolution_ratio
                    elif key == "parameter_4":
                        self.__parameter_4 = value * self._image_resolution_ratio
                    elif key == "parameter_5":
                        self.__parameter_5 = value * self._image_resolution_ratio

                if self.__camera_name is None or \
                        self.__camera_fov is None or \
                        self.__sensor_width is None or \
                        self.__sensor_height is None or \
                        self.__icx is None or \
                        self.__icy is None or \
                        self.__ratio is None or \
                        self.__image_width is None or \
                        self.__image_height is None or \
                        self.__calibration_ratio is None or \
                        self.__parameter_0 is None or \
                        self.__parameter_1 is None or \
                        self.__parameter_2 is None or \
                        self.__parameter_3 is None or \
                        self.__parameter_4 is None or \
                        self.__parameter_5 is None:
                    warnings.warn("You're not passing the complete parameter. please refer to the documentation here "
                                  "https://github.com/perseverance-tech-tw/moildev ")

                else:
                    self.__init_alpha_rho_table()
                    self.__import_moildev()
        else:
            self.__set_camera_parameter(file_camera_parameter, camera_type)
            if self.__camera_name is not None:
                self.__init_alpha_rho_table()
                self.__import_moildev()

    def __set_camera_parameter(self, parameter, camera_type):
        """
        Set up the configuration of the camera parameter

        Args:
            parameter: the *.json file
            camera_type: type of the camera

        Returns:
            None
        """
        with open(parameter) as f:
            try:
                data = json.load(f)
                if camera_type in data.keys():
                    self.__camera_name = data[camera_type]["cameraName"]
                    self.__camera_fov = data[camera_type]["cameraFov"] if "cameraFov" in data[
                        camera_type].keys() else 220
                    self.__sensor_width = data[camera_type]['cameraSensorWidth']
                    self.__sensor_height = data[camera_type]['cameraSensorHeight']
                    self.__icx = int(data[camera_type]['iCx'] * self._image_resolution_ratio)
                    self.__icy = int(data[camera_type]['iCy'] * self._image_resolution_ratio)
                    self.__ratio = data[camera_type]['ratio']
                    self.__image_width = int(data[camera_type]['imageWidth'] * self._image_resolution_ratio)
                    self.__image_height = int(data[camera_type]['imageHeight'] * self._image_resolution_ratio)
                    self.__calibration_ratio = data[camera_type]['calibrationRatio']
                    self.__parameter_0 = data[camera_type]['parameter0'] * self._image_resolution_ratio
                    self.__parameter_1 = data[camera_type]['parameter1'] * self._image_resolution_ratio
                    self.__parameter_2 = data[camera_type]['parameter2'] * self._image_resolution_ratio
                    self.__parameter_3 = data[camera_type]['parameter3'] * self._image_resolution_ratio
                    self.__parameter_4 = data[camera_type]['parameter4'] * self._image_resolution_ratio
                    self.__parameter_5 = data[camera_type]['parameter5'] * self._image_resolution_ratio

                else:
                    if "cameraName" in data.keys() and camera_type is None:
                        with open(parameter) as file:
                            data = json.load(file)
                            self.__camera_name = data["cameraName"]
                            self.__camera_fov = data["cameraFov"] if "cameraFov" in data.keys() else 220
                            self.__sensor_width = data['cameraSensorWidth']
                            self.__sensor_height = data['cameraSensorHeight']
                            self.__icx = int(data['iCx'] * self._image_resolution_ratio)
                            self.__icy = int(data['iCy'] * self._image_resolution_ratio)
                            self.__ratio = data['ratio']
                            self.__image_width = int(data['imageWidth'] * self._image_resolution_ratio)
                            self.__image_height = int(data['imageHeight'] * self._image_resolution_ratio)
                            self.__calibration_ratio = data['calibrationRatio']
                            self.__parameter_0 = data['parameter0'] * self._image_resolution_ratio
                            self.__parameter_1 = data['parameter1'] * self._image_resolution_ratio
                            self.__parameter_2 = data['parameter2'] * self._image_resolution_ratio
                            self.__parameter_3 = data['parameter3'] * self._image_resolution_ratio
                            self.__parameter_4 = data['parameter4'] * self._image_resolution_ratio
                            self.__parameter_5 = data['parameter5'] * self._image_resolution_ratio

                    else:
                        warnings.warn("Please Check your parameter file. \n"
                                      "If inside the file has multiple camera parameter, typing the name of camera!!\n"
                                      "see detail documentation here https://github.com/perseverance-tech-tw/moildev\n"
                                      "or you can email to 'perseverance.tech.tw@gmail.com'")
            except:
                print("no data found")

    def __init_alpha_rho_table(self):
        """
        Create list for initial corresponding alpha to rho(height image).

        Returns:
            Initial alpha and rho table.
        """
        for i in range(1800*3):
            alpha = i / 10 * math.pi / 180
            self.__alpha_to_rho_table.append(
                (self.__parameter_0 * alpha * alpha * alpha * alpha * alpha * alpha +
                 self.__parameter_1 * alpha * alpha * alpha * alpha * alpha +
                 self.__parameter_2 * alpha * alpha * alpha * alpha +
                 self.__parameter_3 * alpha * alpha * alpha +
                 self.__parameter_4 * alpha * alpha +
                 self.__parameter_5 * alpha) * self.__calibration_ratio)
            i += 1

        i = 0
        index = 0
        while i < 1800*3:
            while index < self.__alpha_to_rho_table[i]:
                self.__rho_to_alpha_table.append(i)
                index += 1
            i += 1

        while index < 3600*3:
            self.__rho_to_alpha_table.append(i)
            index += 1

    def __import_moildev(self):
        """
        Create moildev instance from Moildev SDK share object library.

        Returns:
            Moildev object (private attribute for this class)
        """
        self.__create_maps()
        self.__moildev = MoilCV.MoilCV(
            self.__camera_name,
            self.__sensor_width,
            self.__sensor_height,
            self.__icx,
            self.__icy,
            self.__ratio,
            self.__image_width,
            self.__image_height,
            self.__calibration_ratio,
            self.__parameter_0,
            self.__parameter_1,
            self.__parameter_2,
            self.__parameter_3,
            self.__parameter_4,
            self.__parameter_5)

        self.__moilcl = None
        if has_moilcl:
            try:
                self.__moilcl = MoilCL.MoilCL(
                    self.__camera_name,
                    self.__sensor_width,
                    self.__sensor_height,
                    self.__icx,
                    self.__icy,
                    self.__ratio,
                    self.__image_width,
                    self.__image_height,
                    self.__calibration_ratio,
                    self.__parameter_0,
                    self.__parameter_1,
                    self.__parameter_2,
                    self.__parameter_3,
                    self.__parameter_4,
                    self.__parameter_5)
            except Exception as e:
                print(f"Failed to initialize MoilCL: {e}")
                self.__moilcl = None


    def __create_maps(self):
        """
            Initialize mapping and result matrices with zeros.

        This function creates and initializes the following:
        - `self.__map_x`: A zero matrix of shape (image_height, image_width) with dtype float32.
        - `self.__map_y`: A zero matrix of shape (image_height, image_width) with dtype float32.
        - `self.__res`: A zero matrix of shape (image_height, image_width, 3) with dtype uint8.

        These matrices are used for image processing operations within the class.

        Returns:
            None
        """
        self.__map_x = np.zeros((self.__image_height, self.__image_width), dtype=np.float32)
        self.__map_y = np.zeros((self.__image_height, self.__image_width), dtype=np.float32)
        size = self.__image_height, self.__image_width, 3
        self.__res = np.zeros(size, dtype=np.uint8)

    @classmethod
    def version(cls):
        """
        Showing the information of the version moildev library.

        Returns:
            Moildev version information
        """
        MoilCV.version()

    @property
    def camera_name(self):
        """
        Get camera name used.

        Returns:
            Camera name (string)
        """
        return self.__camera_name

    @property
    def sensor_width(self):
        """
        Get sensor width used.

        Returns:
            Camera name (string)
        """
        return self.__sensor_width

    @property
    def sensor_height(self):
        """
        Get sensor height used.

        Returns:
            Camera name (string)
        """
        return self.__sensor_height

    @property
    def ratio(self):
        """
        Get ratio used.

        Returns:
            Camera name (string)
        """
        return self.__ratio

    @property
    def calibration_ratio(self):
        """
        Get calibration ratio used.

        Returns:
            Camera name (string)
        """
        return self.__calibration_ratio

    @property
    def camera_fov(self):
        """
        Get Field of View (FoV) from camera used.

        Returns:
            FoV camera (int)
        """
        return self.__camera_fov

    @property
    def icx(self):
        """
        Get center image x-axis from camera used.

        Returns:
            Image center X (int)
        """
        return self.__icx

    @property
    def icy(self):
        """
        Get center image y-axis from camera used.

        Returns:
            Image center Y(int)
        """
        if self.__icy is not None:
            return self.__icy

    @property
    def image_width(self):
        """
        Get the width of the image used.

        Returns:
            image width(int)
        """
        return self.__image_width

    @property
    def image_height(self):
        """
        Get the height of the image used.

        Returns:
            image height(int)
        """
        return self.__image_height

    @property
    def param_0(self):
        """
        Get the value of calibration parameter_0 from camera used.

        Returns:
            Parameter_0 (float)
        """
        return self.__parameter_0

    @property
    def param_1(self):
        """
        Get the value of calibration parameter_1 from camera used.

        Returns:
            Parameter_1 (float)
        """
        return self.__parameter_1

    @property
    def param_2(self):
        """
        Get the value of calibration parameter_2 from camera used.

        Returns:
            Parameter_2 (float)
        """
        return self.__parameter_2

    @property
    def param_3(self):
        """
        Get the value of calibration parameter_3 from camera used.

        Returns:
            Parameter_3 (float)
        """
        return self.__parameter_3

    @property
    def param_4(self):
        """
        Get the value of calibration parameter_4 from camera used.

        Returns:
            Parameter_4 (float)
        """
        return self.__parameter_4

    @property
    def param_5(self):
        """
        Get the value of calibration parameter_5 from camera used.

        Returns:
            Parameter_5 (float)
        """
        return self.__parameter_5

    def maps_anypoint_mode1(self, alpha, beta, zoom):
        """
        Generate a pair of X-Y Maps for the specified alpha, beta and zoom parameters,
        and then utilize the resulting X-Y Maps to remap the original fisheye image to the target angle image.
        This function has 2 mode to generate maps anypoint, mode 1 is for tube application and
        mode 2 usually for car application

        Args:
            alpha: value of zenith distance(float).
            beta: value of azimuthal distance based on cartography system(float)
            zoom: value of zoom(float)

        Returns:
            mapX: the mapping matrices X
            mapY: the mapping matrices Y

        .. code-block :: markdown

            please reference: https://github.com/perseverance-tech-tw/moildev
        """
        if beta < 0:
            beta = beta + 360
        if alpha < -110 or alpha > 110 or beta < 0 or beta > 360:
            alpha = 0
            beta = 0

        else:
            alpha = -110 if alpha < -110 else alpha
            alpha = 110 if alpha > 110 else alpha
            beta = 0 if beta < 0 else beta
            beta = 360 if beta > 360 else beta
        
        if self.__moilcl is not None:
            self.__moilcl.AnyPointM(self.__map_x, self.__map_y, alpha, beta, zoom)
        else:
            self.__moildev.AnypointM(self.__map_x, self.__map_y, alpha, beta, zoom)

        return self.__map_x, self.__map_y

    def maps_anypoint_mode2(self, pitch, yaw, zoom):
        """
        Generate a pair of X-Y Maps for the specified pitch, yaw, and roll also zoom parameters,
        and then utilize the resulting X-Y Maps to remap the original fisheye image to the target image.

        Args:
            pitch: pitch rotation (from -110 to 110 degree)
            yaw: yaw rotation (from -110 to 110 degree)
            zoom: zoom scale (1 - 20)

        Returns:
            mapX: the mapping matrices X
            mapY: the mapping matrices Y
        """
        if pitch < - 110 or pitch > 110 or yaw < -110 or yaw > 110:
            pitch = 0
            yaw = 0

        else:
            pitch = -110 if pitch < -110 else pitch
            pitch = 110 if pitch > 110 else pitch
            yaw = -110 if yaw < -110 else yaw
            yaw = 110 if yaw > 110 else yaw
        
        if self.__moilcl is not None:
            self.__moilcl.AnyPointM2(self.__map_x, self.__map_y, pitch, yaw, zoom)
        else:
            self.__moildev.AnyPointM2(self.__map_x, self.__map_y, pitch, yaw, zoom)

        return self.__map_x, self.__map_y

    def maps_anypoint_car(self, pitch, yaw, roll, zoom):
        """
        Generate a pair of X-Y Maps for the specified pitch, yaw, and roll also zoom parameters,
        and then utilize the resulting X-Y Maps to remap the original fisheye image to the target image.

        Args:
            pitch: pitch rotation (from -110 to 110 degree)
            yaw: yaw rotation (from -110 to 110 degree)
            roll: roll rotation (from -110 to 110 degree)
            zoom: zoom scale (1 - 20)

        Returns:
            mapX: the mapping matrices X
            mapY: the mapping matrices Y
        """
        if pitch < - 110 or pitch > 110 or yaw < -110 or yaw > 110 or roll < -110 or roll > 110:
            pitch = 0
            yaw = 0
            roll = 0

        else:
            pitch = -110 if pitch < -110 else pitch
            pitch = 110 if pitch > 110 else pitch
            yaw = -110 if yaw < -110 else yaw
            yaw = 110 if yaw > 110 else yaw
            roll = 110 if roll > 110 else roll
            roll = 110 if roll > 110 else roll
        self.__moildev.AnypointCar(self.__map_x, self.__map_y, pitch, yaw, roll, zoom)
        return self.__map_x, self.__map_y

    def maps_panorama_tube(self, alpha_min, alpha_max):
        """
        To generate a pair of X-Y Maps for alpha within 0 ... alpha_max degree, the result X-Y Maps can be used later
        to generate a panorama image from the original fisheye image.

        Args:
            alpha_min: the minimum alpha degree given
            alpha_max: the maximum alpha degree given. The recommended value is half of camera FOV. For example, use
                        90 for a 180 degree fisheye images and use 110 for a 220 degree fisheye images.

        Returns:
            mapX: the mapping matrices X
            mapY: the mapping matrices Y

        .. code-block :: markdown

            please reference: https://github.com/perseverance-tech-tw/moildev
        """
        if alpha_min < 5:
            alpha_min = 5
        
        if self.__moilcl is not None:
            self.__moilcl.PanoramaTube(self.__map_x, self.__map_y, alpha_min,  alpha_max)
        else:
            self.__moildev.PanoramaTube(self.__map_x, self.__map_y, alpha_min, alpha_max)
        return self.__map_x, self.__map_y

    def maps_panorama_car(self, alpha_max, ic_alpha_degree, ic_beta_degree, flip=False):
        """
        To generate a pair of X-Y Maps for alpha within 0 alpha_max degree, the result X-Y Maps can be used later
        to generate a panorama image from the original fisheye image. The panorama image centered at the 3D
        direction with alpha = ic_alpha_degree and beta = ic_beta_degree.

        Args:
            alpha_max : max of alpha. The recommended value is half of camera FOV. For example, use
                        90 for a 180 degree fisheye images and use 110 for a 220 degree fisheye images.
            ic_alpha_degree : alpha angle of panorama center.
            ic_beta_degree : beta angle of panorama center.
            flip : flip image panorama.

        Returns:
            mapX
            mapY

        .. code-block :: markdown

            please reference: https://github.com/perseverance-tech-tw/moildev
        """
        # Check the operating system
        os_type = platform.system()

        # Initialize the architecture variable
        arch = None
        if os_type == "Linux":
            # If the OS is Linux, check the architecture
            try:
                arch = os.uname().machine
            except AttributeError:
                # If os.uname() fails, use platform.machine() as fallback
                arch = platform.machine()
        elif os_type == "Windows":
            # On Windows, use platform.machine() to detect architecture
            arch = platform.machine()

        if self.__moilcl is not None:
            self.__moilcl.PanoramaCar(self.__map_x, self.__map_y, alpha_max, ic_alpha_degree, ic_beta_degree, flip)
        else:
            if arch and arch == "aarch64" or os_type == "Linux":
                self.__moildev.PanoramaCar(self.__map_x, self.__map_y, alpha_max, ic_alpha_degree, ic_beta_degree, flip)
            else:
                self.__moildev.PanoramaCar(self.__map_x, self.__map_y, alpha_max, ic_alpha_degree, ic_beta_degree, flip,
                                        False)
        return self.__map_x, self.__map_y

    def maps_panorama_rt(self, alpha_max, ic_alpha_degree, ic_beta_degree):
        """
        To generate a pair of X-Y Maps for alpha within 0..alpha_max degree, the result X-Y Maps can be used later
        to generate a panorama image from the original fisheye image. The panorama image centered at the 3D
        direction with alpha = ic_alpha_degree and beta = ic_beta_degree.

        Args:
            alpha_max : max of alpha. The recommended value is half of camera FOV. For example, use
                        90 for a 180 degree fisheye images and use 110 for a 220 degree fisheye images.
            ic_alpha_degree : alpha angle of panorama center.

            ic_beta_degree : beta angle of panorama center.

        Returns:
            mapX
            mapY

        .. code-block :: markdown

            please reference: https://github.com/perseverance-tech-tw/moildev
        """
        self.__moildev.MapsPanoramaM_Rt(self.__map_x, self.__map_y, alpha_max, ic_alpha_degree, ic_beta_degree)
        return self.__map_x, self.__map_y

    def anypoint_mode1(self, image, alpha, beta, zoom):
        """
        Generate anypoint view image. for mode 1, the result rotation is betaOffset degree rotation around the
        Z-axis(roll) after alphaOffset degree rotation around the X-axis(pitch). for mode 2, The result rotation
        is thetaY degree rotation around the Y-axis(yaw) after thetaX degree rotation around the X-axis(pitch).

        Args:
            image: source image given
            alpha: the alpha offset that corespondent to the pitch rotation
            beta: the beta offset that corespondent to the yaw rotation
            zoom: decimal zoom factor, normally 1..12


        Returns:
            anypoint image

        .. code-block :: markdown

            please reference: https://github.com/perseverance-tech-tw/moildev
        """
        map_x, map_y = self.maps_anypoint_mode1(alpha, beta, zoom)
        image = cv2.remap(image, map_x, map_y, cv2.INTER_LINEAR)
        return image

    def anypoint_mode2(self, image, pitch, yaw, zoom):
        """
        Generate anypoint view image. for mode 1, the result rotation is betaOffset degree rotation around the
        Z-axis(roll) after alphaOffset degree rotation around the X-axis(pitch). for mode 2, The result rotation
        is thetaY degree rotation around the Y-axis(yaw) after thetaX degree rotation around the X-axis(pitch).

        Args:
            image: source image given
            pitch: the alpha offset that corespondent to the pitch rotation
            yaw: the beta offset that corespondent to the yaw rotation
            zoom: decimal zoom factor, normally 1..12


        Returns:
            anypoint image

        .. code-block :: markdown

            please reference: https://github.com/perseverance-tech-tw/moildev
        """
        map_x, map_y = self.maps_anypoint_mode2(pitch, yaw, zoom)
        image = cv2.remap(image, map_x, map_y, cv2.INTER_LINEAR)
        return image

    def anypoint_car(self, image, pitch, yaw, roll, zoom):
        """
        Anypoint car mode with roll rotation

        Args:
            image: source image given
            pitch: the alpha offset that corespondent to the pitch rotation
            yaw: the beta offset that corespondent to the yaw rotation
            roll: the beta offset that corespondent to the yaw rotation
            zoom: decimal zoom factor, normally 1..12


        Returns:
            anypoint image

        .. code-block :: markdown

            please reference: https://github.com/perseverance-tech-tw/moildev
        """
        map_x, map_y = self.maps_anypoint_car(pitch, yaw, roll, zoom)
        image = cv2.remap(image, map_x, map_y, cv2.INTER_LINEAR)
        return image

    def panorama_tube(self, image, alpha_min, alpha_max):
        """
        The panorama image

        Args:
            image: image source given
            alpha_min:
            alpha_max:

        Returns:
            Panorama view image

        .. code-block :: markdown

            please reference: https://github.com/perseverance-tech-tw/moildev
        """
        map_x, map_y = self.maps_panorama_tube(alpha_min, alpha_max)
        image = cv2.remap(image, map_x, map_y, cv2.INTER_LINEAR)
        return image

    def panorama_car(self, image, alpha_max, alpha, beta, left, right, top, bottom, flip=False):
        """
        The function that generate a moil dash panorama image from fisheye camera.
        the image can control by alpha to change the pitch direction and beta for yaw direction.
        in order to select the roi, we can control by the parameter such as left, right, top, and bottom.

        Args:
            image: input fisheye image
            alpha_max:
            alpha: change the pitch direction(0 ~ 180)
            beta: change the yaw direction(-90 ~ 90)
            left: crop the left image by scale(0 ~ 1)
            right: crop the right image by scale(0 ~ 1)
            top: crop the top image by scale(0 ~ 1)
            bottom: crop the bottom image by scale(0 ~ 1)
            flip: Horizontal flip (Bool)

        Returns:
            Panorama image
        """
        map_x, map_y = self.maps_panorama_car(alpha_max, alpha, beta, flip)
        image = cv2.resize(cv2.remap(image, map_x, map_y, cv2.INTER_LINEAR),
                           (image.shape[1] * 2, image.shape[0]))
        image = image[round(image.shape[0] * (top + 0.3)):round(image.shape[0] * (top + 0.3)) +
                      round(image.shape[0] * (bottom - 0.3)),
                      round(image.shape[1] * left):
                      round(image.shape[1] * left) + round(image.shape[1] * (right - left))]

        return image

    def recenter(self, image, alpha_max, alpha, beta):
        """
        Change the optical point of fisheye image.

        Args:
            image: input image
            alpha_max: max of alpha. The recommended value is half of camera FOV. For example, use
                    90 for a 180 degree fisheye images and use 110 for a 220 degree fisheye images.
            alpha: alpha angle of panorama center
            beta: beta angle of panorama center

        Returns:
            reverse image
        """
        image = self.__moildev.revPanorama(image, alpha_max, alpha, beta)
        return image

    def get_alpha_from_rho(self, rho):
        """
        Get the alpha from rho image.

        Args:
            rho: the value of rho given

        Returns:
            alpha
        """
        if rho >= 0:
            return self.__rho_to_alpha_table[rho] / 10
        else:
            return -self.__rho_to_alpha_table[-rho] / 10

    def get_rho_from_alpha(self, alpha):
        """
        Get rho image from alpha given.

        Args:
            alpha: the value of alpha given

        Returns:
            rho image
        """
        return self.__alpha_to_rho_table[round(alpha * 10)]

    def get_alpha_beta(self, coordinate_x, coordinate_y, mode=1):
        """
        Get the alpha beta from specific coordinate image.

        Args:
            coordinate_x:
            coordinate_y:
            mode:

        Returns:
            alpha, beta (if you get none, the coordinate is out of range that can cover)

        .. code-block :: markdown

            please reference: https://github.com/perseverance-tech-tw/moildev
        """
        delta_x = coordinate_x - self.__icx
        delta_y = -(coordinate_y - self.__icy)
        range_left = coordinate_x - (self.__icx - self.get_rho_from_alpha(110) - 4)
        range_right = self.image_width - (self.__icx - self.get_rho_from_alpha(110) + 4)
        if range_left >= 0 and coordinate_x <= range_right:
            if mode == 1:
                r = round(math.sqrt(math.pow(delta_x, 2) + math.pow(delta_y, 2)))
                alpha = self.get_alpha_from_rho(r)
                if coordinate_x == self.__icy:
                    angle = 0
                else:
                    angle = (math.atan2(delta_y, delta_x) * 180) / math.pi
                beta = 90 - angle
            else:
                alpha = self.get_alpha_from_rho(delta_y)
                beta = self.get_alpha_from_rho(delta_x)

        else:
            alpha, beta = None, None

        return alpha, beta

    def get_coordinate_from_alpha_beta(self, alpha, beta, mode=1):
        """
        Reverse mapping: from alpha, beta -> image coordinates (x, y)
        """
        if alpha is None or beta is None:
            return None, None

        max_deg = self.camera_fov//2
        if abs(alpha) > max_deg:
            return None, None

        if mode == 1:
            # Polar inverse mapping
            rho = self.get_rho_from_alpha(alpha)
            angle = 90 - beta
            angle_rad = math.radians(angle)
            dx = rho * math.cos(angle_rad)
            dy = rho * math.sin(angle_rad)

        elif mode == 2:
            def rho_with_sign(angle_deg):
                return math.copysign(self.get_rho_from_alpha(abs(angle_deg)), angle_deg)
            dx = rho_with_sign(beta)
            dy = rho_with_sign(alpha)

        else:
            raise ValueError("Invalid mode. Use mode=1 (polar) or mode=2 (orthogonal).")

        x = round(self.__icx + dx)
        y = round(self.__icy - dy)

        cover = self.get_rho_from_alpha(max_deg) + 4
        if abs(x - self.__icx) > cover or abs(y - self.__icy) > cover:
            return None, None

        return x, y