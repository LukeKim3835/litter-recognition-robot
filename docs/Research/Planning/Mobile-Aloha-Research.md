# ACT-Plus-Plus

## Summary:

Repo link: https://github.com/MarkFzp/act-plus-plus

Aloha Mobile implements ACT, Diffusion Policy, and VINN.

An Action Chunking Transformer is a novel imitation learning algorithm designed to handle the complexities of fine-grained robotic manipulation tasks. It leverages the strengths of action chunking and the Transformer architecture to improve the learning and execution of these tasks. (https://github.com/KhaledSharif/robot-transformers)

Article describing ACTs: https://radekosmulski.com/how-to-train-your-robot-with-a-transformer/

Paper on Diffusion Policies: https://3d-diffusion-policy.github.io/

Paper on VINN: https://www.roboticsproceedings.org/rss18/p010.pdf

## Technologies Used:
- Languages: 
	- Python
- Libraries:
	- Torchvision
	- PyTorch
	- PyQuaternion
	- PyYAML
	- rospkg
	- Pexpect
	- dm_control
	- OpenCV
	- Matplotlib
	- Packaging
	- H5py
- Software:
	- Conda
	- MuJoCo
	- Einops
	- iPython


## Repo Structure:
- imitate_episodes.py Train and Evaluate ACT 
- policy.py An adaptor for ACT policy
- detr Model definitions of ACT, modified from DETR
- sim_env.py Mujoco + DM_Control environments with joint space control
- ee_sim_env.py Mujoco + DM_Control environments with EE space control
- scripted_policy.py Scripted policies for sim environments
- constants.py Constants shared across files
- utils.py Utils such as data loading and helper functions
- visualize_episodes.py Save videos from a .hdf5 dataset


## Additional Information:

Mobile Aloha Paper: https://mobile-aloha.github.io/resources/mobile-aloha.pdf

Main Robotics Setup Tutorial: https://docs.google.com/document/d/1_3yhWjodSNNYlpxkRCPIlvIAaQ76Nqk2wsqhnEVM6Dc/edit

Forked repo: https://github.com/MarkFzp/mobile-aloha?tab=readme-ov-file

Main website: https://mobile-aloha.github.io/
