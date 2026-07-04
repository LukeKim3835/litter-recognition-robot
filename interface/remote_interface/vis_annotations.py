import json
import matplotlib
matplotlib.use('Qt5Agg')  # or 'Qt5Agg', 'GTK3Agg', etc. depending on what's installed
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.widgets import Button
import os
from PIL import Image

# Load the annotations from the JSON file
with open('annotations.json', 'r') as f:
    annotations = json.load(f)

print(json.dumps(annotations, indent=4))

# Initialize the current index
current_index = 0

# Function to display an image with its bounding box
def display_image(index):
    # Clear the current figure
    plt.clf()
    
    # Get the annotation data
    annotation_data = annotations[index]
    image_path = annotation_data['image_path']
    bbox = annotation_data['annotation']
    
    # Load and display the image
    if os.path.exists(image_path):
        img = Image.open(image_path)
        fig, ax = plt.subplots(1)
        ax.imshow(img)
        
        # Create a Rectangle patch for the bounding box
        rect = patches.Rectangle(
            (bbox['x'], bbox['y']), 
            bbox['width'], 
            bbox['height'], 
            linewidth=2, 
            edgecolor='r', 
            facecolor='none'
        )
        
        # Add the rectangle to the Axes
        ax.add_patch(rect)
        
        # Set the title with image information
        plt.title(f"Image: {os.path.basename(image_path)}\nBounding Box: x={bbox['x']}, y={bbox['y']}, w={bbox['width']}, h={bbox['height']}")
        
        # Add navigation buttons
        plt.subplots_adjust(bottom=0.2)
        ax_prev = plt.axes([0.3, 0.05, 0.1, 0.075])
        ax_next = plt.axes([0.6, 0.05, 0.1, 0.075])
        
        btn_prev = Button(ax_prev, 'Previous')
        btn_next = Button(ax_next, 'Next')
        
        def on_prev(event):
            global current_index
            current_index = (current_index - 1) % len(annotations)
            plt.close()
            display_image(current_index)
            
        def on_next(event):
            global current_index
            current_index = (current_index + 1) % len(annotations)
            plt.close()
            display_image(current_index)
            
        btn_prev.on_clicked(on_prev)
        btn_next.on_clicked(on_next)
        
        # Instead of plt.show(), save the figure
        output_path = f"output_{index}.png"
        plt.savefig(output_path)
        print(f"Saved figure to {output_path}")
        plt.close()
    else:
        print(f"Error: Image file not found at {image_path}")
        if index + 1 < len(annotations):
            display_image(index + 1)
        else:
            print("No more images to display.")

# Start displaying images
if annotations:
    print(f"Found {len(annotations)} annotated images.")
    i_s = [i for i in range(len(annotations))]
    for i in i_s:
        display_image(i)
else:
    print("No annotations found in the JSON file.")
