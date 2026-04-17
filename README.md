# Video Conference Using Fisheye
## Outline

- [Token](#token)
 
- [Need to Instal](#need-to-instal)
   - [Python](#python)
   - [OS Windows](#os-windows)
   - [OS Linux](#os-linux)

- [Developer Instalation Guide](#developer-instalation-guide)
  - [1. Clone the Project from GitHub repository](#1-clone-this-repository)
  - [2. Execute Directly Using Python Command](#2-execute-directly-using-python-command)
    - [A. Change Working Directory](#a-change-working-directory)
    - [B. Set Up Virtual Environment](#b-set-up-virtual-environment)
  - [3. Run Program](#3-run-program)
  - [4. Build for AArch64 (Raspberry Pi/Jetson Nano) using Docker](#4-build-for-aarch64-raspberry-pijetson-nano-using-docker)

- [User Instalation Guide](#user-instalation-guide)
  - [Download and Instal Moil Meeting (OS Windows)](#download-and-instal-moil-meeting-os-windows)
  - [1. Install Program](#1-install-program)
  - [2. Uninstall Program](#2-uninstall-program)
  - [Download and Instal Moil Meeting (OS Linux)](#download-and-instal-moil-meeting-os-linux)
  - [1. Install and Uninstall Program](#1-install-and-uninstall-program)
----

## [Token](#outline)

**All Data Camera Parameter:**
| Token                                     | Expiration  |
|-------------------------------------------|-------------|
| zo3xYDow2Srjzy9K8uTR                      | 2026-12-12  |
| uU5FXwDa81zOP9EJQ9OvFX3khiMknk           | No Expiration|

**Limited Data Camera Parameter:**

| Token                                     | Expiration  |
|-------------------------------------------|-------------|
| 2imqNTDEOJewFb1Imn8O                      | 2026-12-12  |

**Expired Token:**

| Token                                     | Expiration  |
|-------------------------------------------|-------------|
| q7mye0oJiQOUR3EoTsMH                     | 2024-09-06  |

----

## [Need to Instal](#outline)
### [Python](#outline)
### [OS Windows](#outline)
First, download [OBS Studio](https://obsproject.com/download) Once downloaded, proceed to install OBS on your device. Once the installation process is complete, open the OBS application and click the Start Virtual Camera button to begin. When you are finished using OBS, you can easily close the application. 

### [OS Linux](#outline)
-  First, Need to disable Secure Boot in BIOS. <br>
-  Second, Install **libxcb** & **v4l2loopback** with this command in terminal .
```
sudo apt install libxcb-cursor0
```
```
sudo apt install v4l2loopback-dkms v4l2loopback-utils
```

----
## [Developer Instalation Guide](#outline)
### [1. Clone this repository](#outline)
To download the code from the repository to your local machine, use the following git clone command:
```
$ git clone https://github.com/perseverance-tech-tw/video-conference-using-fisheye.git
```
This command will create a copy of the repository on your local machine, allowing you to access and modify the code.

### [2. Execute Directly Using Python Command](#outline)
#### [A. Change Working Directory](#outline)

After successfully cloning the repository, change the working directory. You can use the following command in the command line. 
```
$ cd video-conference-using-fisheye
```

#### [B. Set Up Virtual Environment](#outline)

Before installing the library requirements, you must have Python 3.9.13 and update your existing PIP packages to the latest version. You can use the command:
- [Python 3.9.13](https://www.python.org/downloads/release/python-3913/)
```
$ pip install --upgrade pip
```

Followed by the name of the package. This command will let you download and install the latest version of the package, replacing the older version that was previously installed.

With the environment activated, you can install all required packages. The packages will be installed in the virtual environment and will not affect the global Python installation.
```
$ pip install -r requirements.txt
```

### [3. Run Program](#outline)

Once everything is ready you need to change directory to src using this command:
```
$ cd src
```

run the main program in your terminal, you can type the following command:
```
$ python main.py
```
or
```
$ python3 main.py
```
Ensure that you are in the correct directory (usually the root directory of the project) and that all dependencies and plugins are properly set up before executing this command.

or

You can use the PyCharm IDE to develop or modify the code of Video Conference Using Fisheye. Ensure that Step Number 2 above was successfully executed.

- Open PyCharm IDE.
- Choose "Open" from the main menu.
- Navigate to the directory where you have cloned the Video Conference Using Fisheye repository and select the root directory.
- Click "Open" to load the project into PyCharm.
- Select the python interpreter based on the virtual environment you created.
- Run the main.py

Now, you can run the Video Conference Using Fisheye project. Once the program is running, you will see the view as shown in the figure below.

### [4. Build for AArch64 (Raspberry Pi/Jetson Nano) using Docker](#outline)
This project provides a cross-compilation pipeline to build a standalone executable for Linux AArch64 architectures (e.g., Raspberry Pi 4/5, Jetson Nano). Since cross-compiling AArch64 Python applications natively on Windows is not supported, we use Docker with QEMU CPU emulation.

#### **Steps to Build:**
1. Ensure **Docker Desktop** is installed and running on your Windows machine.
2. Open PowerShell and navigate to the project directory.
3. Run the provided build script:
   ```powershell
   .\build_aarch64.ps1
   ```
4. **Wait patiently.** The compilation may take anywhere from 30 minutes to 2 hours because the CPU architecture is being emulated.
5. Once completed, the standalone ELF binary will be located inside the `dist_aarch64` folder.

#### **Common Errors & Troubleshooting:**

**1. "A required privilege is not held by the client" (Windows Symlink Error)**
- **Cause:** When Docker extracts the built files from the Linux container to your Windows host, it attempts to create symbolic links (symlinks, mostly used by Qt/OpenCV libraries like `libQt5Core.so`). Windows by default denies the creation of symlinks for non-administrator users.
- **Impact:** The folder is extracted, but running the program on the AArch64 board might result in a `library not found` crash due to fractured links.
- **Solution:** Compress the `dist` folder into a `.tar.gz` archive *inside* the Docker container before extracting it to Windows. You can run this command to safely package and extract the archive:
  ```powershell
  docker run --name temp_builder --platform linux/arm64 vidcon-aarch64-builder sh -c "pyinstaller --clean -y video-conference-using-fisheye.spec && cd dist && tar -czvf FisheyeVideoConferenceSystem-AArch64.tar.gz FisheyeVideoConferenceSystem" ; docker cp "temp_builder:/app/dist/FisheyeVideoConferenceSystem-AArch64.tar.gz" "./FisheyeVideoConferenceSystem-AArch64.tar.gz" ; docker rm temp_builder
  ```
  Transfer the `.tar.gz` file directly to your target embedded device and extract it there to perfectly preserve all native symlinks.

**2. ModuleNotFoundError for 'torch' or 'ultralytics' on AArch64**
- **Cause:** Heavy ML libraries like `torch` and `ultralytics` are omitted from the AArch64 build pipeline (`requirements-aarch64.txt`) due to severe cross-compilation complexities and their massive runtime footprint on limited embedded boards.
- **Impact:** Using AI-based face tracking or YOLO functionalities on the AArch64 board will lead to a crash.
- **Solution:** Deploy the application as a lightweight client without engaging the AI tracking features on embedded systems.

----
## [User Instalation Guide](#outline)
 This guide provides step-by-step instructions to install and run the Moil Meeting on Windows. 

### [Download and Instal Moil Meeting (OS Windows)](#outline)
### [1. Install Program](#outline)
First,you can access GitHub at https://github.com/perseverance-tech-tw/video-conference-using-fisheye to get the necessary files. On the page, go to the lates releases section and download the file named wiht exstention .exe<br>
<img width="617" height="235" alt="image" src="https://github.com/user-attachments/assets/0bf18ce2-41c9-47dc-812d-3e7bf8370ec9" />

After downloading, run the file as an administrator by right-clicking and selecting Run as Administrator. Follow the installation steps by clicking Next, then choose the folder path where you want to save the program and click Next again. <br>
Wait for the installation process to complete. <br>
<img width="409" height="319" alt="image" align="center" src="https://github.com/user-attachments/assets/c2f43322-c419-47ea-9875-1f04d0a1dbb9" />

Once installed successfully, you can find the Fisheye Video 	
Conference system in the folder you selected earlier.<br>
<img width="395" height="311" alt="image" align="center" src="https://github.com/user-attachments/assets/c67cd3c9-415d-4bcd-90dd-8e7e57fe615e" />

After everything is set up, you are ready to use the FisheyeVideoConference system.<br>
<img width="679" height="370" alt="image" src="https://github.com/user-attachments/assets/62a726dc-ba47-4fdb-84b9-419b5a9477ff" />

### [2. Uninstall Program](#outline)
Inside the folder, you can open the FisheyeVideoConference application to start using it. There is also a file named unins000 which is used to uninstall the program if needed. <br>
<img width="425" height="247" alt="image" src="https://github.com/user-attachments/assets/8714ba9a-1b81-462a-84d9-65fe95e8a8b5" />

Or you can Uninstal by open Apps>Installed apps on your device for unistall the program
<img width="600" height="300" alt="image" src="https://github.com/user-attachments/assets/0449c706-cf2e-4f7c-92e4-a2150061f794" />


### [Download and Instal Moil Meeting (OS Linux)](#outline)
### [1. Install and Uninstall Program](#outline)
First,you can access GitHub at https://github.com/perseverance-tech-tw/video-conference-app-release/releases to get the necessary files. On the page, go to the lates releases section and download the file named with .7z extention. After downloading, extract the FisheyeVideoConference file. You can either extract it here or to a specific folder. <br>
![WhatsApp Image 2025-07-28 at 11 33 41_e0da19b3](https://github.com/user-attachments/assets/91f39893-694c-4884-a95a-443f853f287c)

Once extracted, open the folder and continue opening subfolders until you find the install.sh and uninstall.sh files<br>
<img width="497" height="220" alt="image" src="https://github.com/user-attachments/assets/8b5ef408-6a0a-4537-ae8a-9ee92fe866ef" />

Next, open the terminal and run the following commands To install the application, type ./install.sh and press Enter. The system will begin the installation process. To uninstall the application, type ./uninstall.sh and press Enter.  <br>
<img width="352" height="163" alt="Screenshot from 2025-07-29 14-35-49" src="https://github.com/user-attachments/assets/5dc40fd5-ae49-4e35-b4bd-a84965f1a2bf" />
<img width="352" height="163" alt="Screenshot from 2025-07-29 14-36-38" src="https://github.com/user-attachments/assets/75b51889-7be1-4003-af84-0a3d451d091d" />


After running the install.sh script, the Fisheye Video Conference application will be installed. Simply wait a moment, and the app will appear on your desktop.  <br>
![WhatsApp Image 2025-07-28 at 11 39 41_39b17cf2](https://github.com/user-attachments/assets/16cd2b8d-4ab2-4655-9b97-d15992f18e97)

