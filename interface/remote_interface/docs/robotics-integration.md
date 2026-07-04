# Overview of Django Interface and Robotics Integration

This provides a high-level explanation of how the Django web interface (located under the "interface/remote_interface" directory) interoperates with the hardware-specific robotics code (in the "robotics" directory). 

The primary goal is to manage and control litter collection robots remotely while displaying data that would be useful to an operator.

## Project Structure

### Interface Logic

Located in the `interface/remote_interface/interface/views.py` file, the Django views are used to handle the logic for the web interface.


### Key Interface Pages

The `index` view is the main page that displays the map of robots and the data they have collected.

The `annotate` view is used to annotate images collected by the robots.

The `add_robot` view is used to add a new robot to the system.

The `register_robot` view is used to register a new robot with the system.

The `save_robot_key` view is used to save the robot's API key to the database.

The `get_robot_active` view is used to get the status of a robot.

## Robotics Logic

Function calls are added into the regular routine of the robot controller to communicate with the front-end interface.

The `log_recieve` view is used to log the data collected by the robot.

The `get_robot_active` view is used to get the status of a robot. This tells the robot whether it should be collecting litter or not.


## Communication Flow

### Registering a Robot
Users create a new robot entry through the Django interface (the "Add Robot" page).

The application generates a unique registration key (which is just a UUID) that associates the robot with the user.

This key is required for any future API calls made by the physical robot.

### API Key Usage
Every request from the robot to the Django server (e.g., to log data or update the camera feed) includes its unique "api_key" to identify which robot is sending data.

Similarly, the Django server can look up the robot in the database and create or retrieve associated records.

### Robot Start/Stop

The robot controller has a routine that polls the `get_robot_active` view every 5 steps.

If the robot is currently active, it will continue to collect litter.

If the robot is not active, it will stop collecting litter.

### Logging Data

The robot controller logs data to the `log_recieve` every time it collects litter.

This data is then displayed on the `index` page.

Uploaded logs must conform to the schema:

```json
{
    "type": "litter_collection",
    "api_key": "<robot_api_key>",
    "class_label": "plastic_bottle",
    "image": "<base64_encoded_image>"
}       
```



### Updating the Camera Feed

The robot controller updates the camera feed to the `update_camera_feed` view every 5 steps.

This is then displayed on the `index` page.

Uploaded frames must conform to the schema:

```json
{
    "api_key": "<robot_api_key>",
    "image": "<base64_encoded_frame>"
}
```