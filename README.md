# Video Conference Using Fisheye
## Outline

- [Need to Instal](#need-to-instal)
   - [OS Windows](#os-windows)
   - [OS Linux](#os-linux)

- [Developer Instalation Guide](#developer-instalation-guide)
  - [1. Clone the Project from GitHub repository](#1-clone-this-repository)
  - [2. Execute Directly Using Python Command](#2-execute-directly-using-python-command)
    - [A. Change Working Directory](#a-change-working-directory)
    - [B. Set Up Virtual Environment](#b-set-up-virtual-environment)
  - [3. Run Program](#3-run-program)

- [User Instalation Guide](#user-instalation-guide)
  - [Download and Instal Moil Meeting (OS Windows)](#download-and-instal-moil-meeting-os-windows)
  - [1. Install Program](#1-install-program)
  - [2. Uninstall Program](#2-uninstall-program)
----

## [Need to Instal](#outline)
### [OS Windows](#outline)
First, download [OBS Studio](https://obsproject.com/download) Once downloaded, proceed to install OBS on your device. Once the installation process is complete, open the OBS application and click the Start Virtual Camera button to begin. When you are finished using OBS, you can easily close the application. 

### [OS Linux](#outline)
-  First, Need to disable Secure Boot in BIOS. <br>
-  Second, Install v4l2loopback with this command in terminal .

```
sudo apt install v4l2loopback-dkms v4l2loopback-utils
```
## Developer Instalation Guide 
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

Before installing the library requirements, you should upgrade the existing PIP package to the latest version. You can use the command:
```
$ pip install --upgrade pip
```

Followed by the name of the package. This command will let you download and install the latest version of the package, replacing the older version that was previously installed.

With the environment activated, you can install all required packages. The packages will be installed in the virtual environment and will not affect the global Python installation.
```
$ pip install -r requirements.txt
```

### [3. Run Program](#outline)

Once everything is ready, run the main program in the src directory. In your terminal, you can type the following command:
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


## [User Instalation Guide](#outline)
 This guide provides step-by-step instructions to install and run the Moil Meeting on Windows. 

### [Download and Instal Moil Meeting (OS Windows)](#outline)
### [1. Install Program](#outline)
First,you can access GitHub at https://github.com/perseverance-tech-tw/video-conference-using-fisheye to get the necessary files. On the page, go to the lates releases section and download the file named wiht exstention .exe<br>
<img width="1234" height="470" alt="image" src="https://github.com/user-attachments/assets/0bf18ce2-41c9-47dc-812d-3e7bf8370ec9" />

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
<img width="1912" height="1024" alt="image" src="https://github.com/user-attachments/assets/0449c706-cf2e-4f7c-92e4-a2150061f794" />
