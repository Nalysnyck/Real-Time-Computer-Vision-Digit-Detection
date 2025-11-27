import cv2
import datetime
import numpy as np

from PIL import Image
from skimage.metrics import structural_similarity as SSIM

ETALONS_LIST = [np.array(Image.open(f'etalons/{i}.bmp')) for i in range(10)]

def image_processing(image, luminosity_threshold, edge_threshold, is_saving):
    binary_image = rgb_to_monochrome(image, luminosity_threshold)

    # delete edge pixels
    binary_image = process_edge_pixels(binary_image)

    # find objects on image
    binary_image, objects_map = outline_objects(binary_image, edge_threshold, is_saving)

    # compare them to etalons
    objects_map = compare_objects(objects_map)

    # sign every object
    binary_image = sign_objects(binary_image, objects_map)

    return binary_image * 255

def rgb_to_monochrome(array, threshold):
    monochrome_array = np.mean(array[..., :3], axis=-1)
    
    binary_monochrome = monochrome_array <= threshold
    
    return np.uint8(binary_monochrome)

def process_edge_pixels(image):
    height, width = image.shape
    
    # Precompute edge pixels
    edge_pixels = set()
    edge_pixels.update((i, 0) for i in range(height))                # Left edge
    edge_pixels.update((i, width - 1) for i in range(height))       # Right edge
    edge_pixels.update((0, j) for j in range(width))                # Top edge
    edge_pixels.update((height - 1, j) for j in range(width))      # Bottom edge

    # Create a mask for the flood fill operation
    mask = np.zeros((height + 2, width + 2), np.uint8)

    for i, j in edge_pixels:
        if image[i, j] == 1:  # Only start filling from white pixels
            # Use flood fill to turn connected 1s into 0s
            cv2.floodFill(image, mask, (j, i), 0, loDiff=0, upDiff=0)

    return image

def outline_objects(monochrome_array, threshold, is_saving):
    height, width = monochrome_array.shape
    objects_map = {}
    
    # Use connected components to label the objects
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(monochrome_array.astype(np.uint8), connectivity=8)

    # Prepare a mask for all labels once
    mask = np.zeros((height, width), dtype=np.uint8)

    for label in range(1, num_labels):
        if stats[label, cv2.CC_STAT_AREA] >= threshold:
            # Get bounding box coordinates directly
            min_x, min_y, w, h = stats[label, cv2.CC_STAT_LEFT], stats[label, cv2.CC_STAT_TOP], stats[label, cv2.CC_STAT_WIDTH], stats[label, cv2.CC_STAT_HEIGHT]
            max_x, max_y = min_x + w - 1, min_y + h - 1
            
            # Create a mask for the current label
            mask[labels == label] = 255

            # Crop and save the object
            cropped_mask = mask[min_y:max_y + 1, min_x:max_x + 1]
            
            # Resize and store in the map
            resized_array = cv2.resize(cropped_mask, (30, 40))
            objects_map[f'{min_y}:{min_x}:{w}:{h}'] = resized_array

            if is_saving:
                # Save the image if required
                save_array_as_image(resized_array, label)

            # Set the edges to the label using efficient slicing
            monochrome_array[min_y:max_y + 1, min_x] = label  # Left edge
            monochrome_array[min_y:max_y + 1, max_x] = label  # Right edge
            monochrome_array[min_y, min_x:max_x + 1] = label  # Top edge
            monochrome_array[max_y, min_x:max_x + 1] = label  # Bottom edge

    return monochrome_array, objects_map

def save_array_as_image(array, index):
    # create an image 
    image = Image.fromarray(array)

    # save image
    image.save(f'screens/{datetime.datetime.now():%Y%m%d_%H%M%S.%f}_{index}.bmp')

def compare_objects(objects_map):
    for object_id in objects_map:
        comparisons = [SSIM(objects_map[object_id], ETALONS_LIST[i]) for i in range(10)]
        objects_map[object_id] = comparisons.index(max(comparisons))
    
    return objects_map

def sign_objects(binary_array, objects_map):
    for object_id in objects_map:
        # Get measures of object
        x, y, w, h = [int(x) for x in object_id.split(':')]

        text = str(objects_map[object_id])

        # Calculate the position: Centered horizontally and slightly below the bounding box
        position = (y, x + h - 3)

        # Draw the number under the object
        cv2.putText(binary_array, text, position, cv2.FONT_HERSHEY_SIMPLEX, 0.75, 150, 2)

    return binary_array