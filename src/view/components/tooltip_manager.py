class TooltipManager:
    # View Limit
    VIEW_LIMIT = "Select the number of views to display "
    VIEW_LIST = "Open View List (F7)"

    # Anypoint Modes
    ANYPOINT_MODE = "Open Anypoint Settings (F8) "
    MODE_CAR = "Switch to Car perspective"
    MODE_TUBE = "Switch to Tube perspective"

    # Navigation
    NAV_UP = "Move view Up"
    NAV_LEFT = "Move view Left"
    NAV_FRONT = "Reset view to Front"
    NAV_RIGHT = "Move view Right"
    NAV_DOWN = "Move view Down"

    # Parameters
    PARAM_X = "Adjust X coordinate"
    PARAM_Y = "Adjust Y coordinate"
    PARAM_ALPHA = "Alpha Angle (Field of View Direction)\n\n"\
                  "• Controls the vertical viewing direction in Tube Mode\n"\
                  "• Range: 0° to 110° from the optical center\n"\
                  "• 0°: Looking straight forward\n"\
                  "• 90°: Looking directly upward/downward\n"\
                  "• Higher values provide more extreme viewing angles"
    PARAM_BETA = "Beta Angle (Panoramic Rotation)\n\n"\
                 "• Controls the horizontal rotation around the optical center\n"\
                 "• Range: -359° to +359° (full circle)\n"\
                 "• 0°: Forward direction\n"\
                 "• 90°: Right side\n"\
                 "• 180°: Backward direction\n"\
                 "• -90°: Left side"
    PARAM_ZOOM = "Adjust Zoom level"
    PARAM_PITCH = "Pitch Angle (Vertical Rotation)\n\n"\
                  "• Controls the vertical rotation in Car Mode\n"\
                  "• Range: -110° to +110°\n"\
                  "• Positive values: Tilt upward\n"\
                  "• Negative values: Tilt downward\n"\
                  "• 0°: Level/horizontal view"
    PARAM_YAW = "Yaw Angle (Horizontal Rotation)\n\n"\
                "• Controls the horizontal rotation in Car Mode\n"\
                "• Range: -110° to +110°\n"\
                "• Positive values: Rotate to the right\n"\
                "• Negative values: Rotate to the left\n"\
                "• 0°: Straight ahead"
    PARAM_CROP_TOP = "Crop Top edge"
    PARAM_CROP_BOTTOM = "Crop Bottom edge"
    PARAM_CROP_LEFT = "Crop Left edge"
    PARAM_CROP_RIGHT = "Crop Right edge"
    PARAM_ROTATE = "Rotate Original Image"

    # Edit Label
    LABEL_NAME = "Enter label name "
    LABEL_CONFIRM = "Confirm label name"
    LABEL_FONT_SIZE = "Select font size"
    LABEL_POSITION = "Select label position"

    # Flip View
    FLIP_H = "Flip Horizontally"
    FLIP_V = "Flip Vertically"
    FLIP_RESET = "Reset Flip"

    # Exit Dialog
    EXIT = """
            <b>Auto Save and Exit</b>
            <ul style="margin: 5px; padding-left: 15px;">
            <li>Automatically save cache to default location</li>
            <li>All current settings will be preserved</li>
            <li>Quick exit without additional prompts</li>
            <li>Data will be available on next startup</li>
            </ul>
        """  
    EXIT_EXPORT = """
                <b>Export Cache and Exit</b>
                <ul style="margin: 5px; padding-left: 15px;">
                <li>Choose custom location to save your cache data</li>
                <li>Select file format and naming convention</li>
                <li>Backup your work to specific folder</li>
                <li>Ideal for sharing or archiving</li>
                </ul>
            """

    # Original View
    ORIGINAL_MENU = " Open Original Fisheye Config (F11) "
    ROTATE_INC = "Increase rotation angle"
    ROTATE_DEC = "Decrease rotation angle"
    ROTATE_INPUT = "Set rotation angle manually"

    # Camera View
    CAM_PAUSE = "Pause camera feed (space)"
    CAM_STOP = "Stop camera feed"
    CAM_RESUME = "Resume camera feed (space)"
    CAM_RESOLUTION = "Select camera resolution"
    CAM_AI_TRACKING = "Enable/Disable AI Tracking"

    # Modes View
    MODES_MENU = "Open Modes Menu (F2)"
    MODE_ORIGINAL = "Switch to Original Mode (O)"
    MODE_DISCUSSION = "Switch to Discussion Mode (D)"
    MODE_GLOBAL = "Switch to Global Mode (G)"
    MODE_PATROL = "Switch to Patrol Mode (Alt + P)"
    MODE_PRESENTATION = "Switch to Presentation Mode"

    # Panorama & Label
    PANO_SET = "Configure Panorama Settings (F9)"
    PANO_SHOW = "Show/Hide Panorama View "
    PANO_SWITCH = "Switch Panorama Mode"
    LABEL_SHOW = "Show/Hide Labels (CTRL + V)"
    LABEL_RESET = "Reset Labels to Default"
    THRESHOLD_V = "Adjust Vertical Threshold"
    THRESHOLD_H = "Adjust Horizontal Threshold"

    # Camera Orientation
    CAM_ORIENTATION = "Set Camera Orientation (F3)"
    ORIENT_UP = "Set camera orientation to Upside (CTRL + U)"
    ORIENT_FRONT = "Set camera orientation to Front (CTRL + F)"
    ORIENT_DOWN = "Set camera orientation to Downside (CTRL + D)"

    # Recorded Videos
    REC_MENU = " Recorded Videos (F4)"
    REC_START = "Start/Stop recording (R)"
    REC_PAUSE = "Pause/Resume recording (R)"
    REC_SORT = "Sort video list"
    REC_REFRESH = "Refresh list"
    REC_PIN = "Pin/Unpin video"
    REC_DELETE = "Delete video"
    REC_PLAY = "Play video"

    # Start Menu
    START_MEDIA_SOURCE = "Choose the source for the video feed (Camera, Media File, or RTSP Stream)"
    START_CAM_DEVICE = "Select the available camera device"
    START_CAM_REFRESH = "Refresh the list of camera devices"
    START_MEDIA_PATH = "Enter the path to the media file"
    START_MEDIA_BROWSE = "Browse for a media file on your computer"
    START_RTSP_URL = "Enter the RTSP stream URL (e.g., rtsp://user:pass@ip:port/stream)"
    START_CAM_PARAMS = "Select the camera processing parameters"
    START_BUTTON = "Start the stream with the selected settings"
    START_HISTORY_ITEM = "Click to load this saved configuration"

    #camera settings
    CAM_SETTINGS = "Open Camera Settings (F1)"

    # Cache
    CACHE_MENU = " Open Cache Menu (F5)"
    CACHE_RESET = " Reset all cached data "
    CACHE_EXPORT = " Export cache to file "
    CACHE_IMPORT = " Import cache from file "
    
    # Documentation
    DOCUMENT = " Open Documentation "

    # About
    ABOUT = " About This Application (F6)"

    # Perspective Transformation
    PT_ACTION = " Open Perspective Transformation Settings (F10) "
    PT_RESET = " Reset Perspective Transformation Settings "
    PT_CANCEL = " Cancel Changes "
    PT_MENU = " Open Perspective Transformation Settings "

    
