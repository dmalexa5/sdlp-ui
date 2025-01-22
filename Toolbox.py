import warnings
from tkinter import Tk
from tkinter.filedialog import askopenfilename
from tkinter.filedialog import askdirectory
import os
from PIL import Image
import cv2
import numpy as np



def sequence_to_packets(data:bytes, chunk_size=1440) -> bytes:
    """Splits a sequence file into packets for transmission."""
    
    # check chunk size
    if chunk_size > 1500:
        warnings.warn("Chunk size exceeds 1500.")
    if chunk_size % 8 != 0:
        raise ValueError("Chunk size must be a multiple of 8.")
    
    packets = []
    while len(data) > chunk_size:
        packets.append(data[:chunk_size])
        data = data[chunk_size:]
    packets.append(data)
    
    for i in range(len(packets)):
        len_chunk = len(packets[i]).to_bytes(2, byteorder='big')
        i_of_total = (i+1).to_bytes(2, byteorder='big') + len(packets).to_bytes(2, byteorder='big')
        packets[i] = b'\x00\x69' + i_of_total + len_chunk + packets[i]
        packets[i] = (len(packets[i]) + 2).to_bytes(2, byteorder='big') + packets[i]
    
    return packets

def open_sequence(file_path:str) -> bytes:
    """Opens a file dialog to select a sequence file and returns the bytes."""

    with open(file_path, 'rb') as file:
        sequence = file.read()
    return sequence

def bmp_to_packets(inum: int, lines_per_packet: int, data: bytes, width:int=1920) -> list:
    """
    Convert a bitmap image into a list of packets.

    Args:
        inum (int): The packet identifier.
        lines_per_packet (int): The number of lines per packet.
        data (bytes): The bitmap image data.
        width (int, optional): The width of each line in pixels. Defaults to 1920.

    Returns:
        list: A list of packets representing the bitmap image.

    Raises:
        ValueError: If the number of bytes in data is not a multiple of the bytes per line or the expected packet size.
        Warning: If the expected packet size exceeds 1500.
        ValueError: If inum is greater than 65535.
    """
    
    # Check expected packet size
    payload_size = lines_per_packet * (width//8) # 240 bytes per line with 6 lines per packet (1440 bytes)

    if len(data) % (width//8) != 0:
        raise ValueError("The number of bytes in data is not a multiple of the bytes per line.")
    if len(data) % (payload_size) != 0:
        raise ValueError("The number of bytes in data is not a multiple of the expected packet size.")
    if (14 + payload_size) > 1500:
        warnings.warn("Expected packet size exceed 1500.")
    if inum > 65535:
        raise ValueError("inum must be less than 65536.")


    #split into packets
    packets = []
    lines = len(data) // (width//8)  # Assuming each line is 1920 pixels wide and 1 bit per pixel = 240 bytes
    num_packets = lines // lines_per_packet

    for i in range(num_packets):
        # Indexing values
        start = i * lines_per_packet * (width//8)
        end = (i + 1) * lines_per_packet * (width//8)
        offset = lines_per_packet*i

        # Create the packet with the header and data neccessary for the projector.
        packet = b'\x05\xAE\x00\x68' + i.to_bytes(2, byteorder='big') + inum.to_bytes(2, byteorder='big') + offset.to_bytes(6, byteorder='big') + data[start:end]
        packets.append(packet)
    return packets

def to_bmp(file_path:str, size:int=1080, width:int=1920) -> bytes:
    """Converts an image file to BMP format and returns the bytes.

    Args:
        file_path (str): The path to the image file.
        size (int, optional): The desired size of the BMP image. Defaults to 1080.
        width (int, optional): The desired width of the BMP image. Defaults to 1920.

    Returns:
        bytes: The bytes representing the BMP image.

    Raises:
        ValueError: If the number of bytes in the image does not match the specified size and width.
    """
    # Resize and convert the image to 1-bit mode (black and white)
    with Image.open(file_path) as img:
        img = img.resize((width, size))
        bmp_data = img.convert("1").tobytes()

    # Check the number of bytes in the image (should never raise a ValueError due to resize)    
    expected_bytes = size * (width // 8)

    if len(bmp_data) != expected_bytes:
        raise ValueError("The number of bytes in the image does not match the specified size and width.")

    return bmp_data
    
def open_image(dir:str=None, size:int=1080, width:int=1920) -> bytes:
    """
    Opens a file dialog to select an image file and converts it to 1-bit BMP format.

    Parameters:
    - dir (str): The path to the image file. If not provided, a file dialog will be opened.
    - size (int): The desired height of the output image in pixels. Default is 1080.
    - width (int): The desired width of the output image in pixels. Default is 1920.

    Returns:
    bytes: The converted image data in BMP format.
    """
    if not dir:
        root = Tk()
        root.withdraw()
        dir = askopenfilename(filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.bmp")])

    # Convert the image to 1-bit BMP format
    bmp_data = to_bmp(dir, size, width)
    return bmp_data

# def open_images(dir:str=None, size:int=1080, width:int=1920) -> list[bytes]:
#     """Opens a file dialog to select a folder containing sliced images and returns a list of bytes.

#     Args:
#         dir (str): The path to the directory containing the images. If not provided, a file dialog will be opened.
#         size (int, optional): The desired size of the images. Defaults to 1080.
#         width (int, optional): The desired width of the images. Defaults to 1920.

#     Returns:
#         list[bytes]: A list of bytes representing the images.
#     """

#     if not dir:
#         #open a file dialog to select a folder
#         root = Tk()
#         root.withdraw()
#         dir = askdirectory()
#         if not dir:
#             return
#     image_files = [f for f in os.listdir(dir) if os.path.isfile(os.path.join(dir, f))]
    

#     # sort image files based on the numerical order of filenames, e.g. 9 is before 10
#     image_files.sort(key=lambda x: int(''.join(filter(str.isdigit, x))))
    
#     # convert each image to 1-bit BMP format and add to the list
#     images = []
#     for file in image_files:
#         file_path = os.path.join(dir, file)
#         if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')): # Check if the file is an image file
            
#             image = to_bmp(file_path, size, width)
#             images.append(image)
#     return images

#write a function open_images like above, but it should also modify the images by adding a black border of 
# 1100 pixels on both left and right side of the images, save the modified image in a new folder created in the same directory
# and return the modified images as a list of bytes

def open_images(dir:str=None, size:int=1080, width:int=1920, save_modified = True) -> list[bytes]:
    """Opens a file dialog to select a folder containing sliced images and returns a list of bytes.

    Args:
        dir (str): The path to the directory containing the images. If not provided, a file dialog will be opened.
        size (int, optional): The desired size of the images. Defaults to 1080.
        width (int, optional): The desired width of the images. Defaults to 1920.

    Returns:
        list[bytes]: A list of bytes representing the images.
    """

    if not dir:
        #open a file dialog to select a folder
        root = Tk()
        root.withdraw()
        dir = askdirectory()
        if not dir:
            return
    image_files = [f for f in os.listdir(dir) if os.path.isfile(os.path.join(dir, f))]
    

    # sort image files based on the numerical order of filenames, e.g. 9 is before 10
    image_files.sort(key=lambda x: int(''.join(filter(str.isdigit, x))))
    
    # convert each image to 1-bit BMP format and add to the list
    images = []
    # Create a subdirectory for modified images
    modified_directory = os.path.join(dir, "modified_images")
    if save_modified and not os.path.exists(modified_directory):
        os.makedirs(modified_directory)

    for file in image_files:
        file_path = os.path.join(dir, file)
        if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')): # Check if the file is an image file
            # Read the image using OpenCV
            image = cv2.imread(file_path)
            if image is not None:
                height, width, channels = image.shape
                residual = int((1440-int(height)%1440)) #this is the residual to compensate for packets as per condition defined in _bmp_to_packets
                top_bottom_padding = int(1440+(residual/2))
                black_top = np.zeros((top_bottom_padding,width, channels), dtype=np.uint8)
                black_bottom = np.zeros((top_bottom_padding,width, channels), dtype=np.uint8)
                modified_image = np.vstack((black_top, image, black_bottom))
                
                # Save the modified image to the modified directory
                if save_modified:
                    modified_image_path = os.path.join(modified_directory, file)
                    cv2.imwrite(modified_image_path, modified_image)
                    modified_image = to_bmp(modified_image_path, size, width)
                
                # Append the modified image to the list
                images.append(modified_image)
            else:
                print(f"Unable to read image: {file}")
    return images


def images_to_packets(images: list[bytes], inum:int=0, lines_per_packet:int=6, width:int=1920) -> list:
    """
    Convert a list of images to packets.

    Args:
        images (list[bytes]): A list of bmp images in bytes format.
        inum (int, optional): The packet index number. Defaults to 0.
        lines_per_packet (int, optional): The number of lines per packet. Defaults to 6.
        width (int, optional): The width of the images. Defaults to 1920.

    Returns:
        list: A list of packets.
    """
    packets = []
    for img in images:
        packets.append(bmp_to_packets(inum, lines_per_packet, data=img))
    return packets

def update_size_in_seq(filename:str, new_size:int, t_exp:float):
    """
    Update the size value in a sequence file.

    Args:
        filename (str): The path to the sequence file.
        new_size (int): The new size value to be updated in the sequence file.

    Returns:
        None
    """
    print(f'The new size is {new_size}')

    #waitfor_per_row = ((t_exp/1080)*1000*4000)-245-2000 #in ticks; 4000 ticks = 1 ms; #subtracted with a #value to offset the error
    new_size_updated = new_size - 1080
    
    with open(filename, 'r') as file:
        lines = file.readlines()
    instance_count = 0;  # count the instances of the word AssignVar and TotalRows together and chnage only the second instance
    for i, line in enumerate(lines):
        #find the line with the word AssignVar and TotalRows together and update the value
        if "AssignVar" in line and "TotalRows" in line:
            parts = lines[i].split()
            for j, part in enumerate(parts):
                if part.isdigit():
                    parts[j] = str(new_size_updated) # Update the size value    
                    lines[i] = " ".join(parts) + '\n'
                    break
        if "AssignVar" in line and "MemStartRow" in line:
            instance_count += 1
            if instance_count == 2:
                parts = lines[i].split()
                for j, part in enumerate(parts):
                    if part.isdigit():
                        parts[j] = str(new_size_updated) # Update the size value
                        lines[i] = " ".join(parts) + '\n'
                        break

        # if "LoadRow" in line:
        #     parts = lines[i].split()
        #     for j, part in enumerate(parts):
        #         if part.isdigit():
        #             parts[j] = str(int(waitfor_per_row)) ## is just arbitraty no to offset the error. Update the wait for load row value based on time exposure
        #             lines[i] = " ".join(parts) + '\n'
        #             break 

    with open(filename, 'w') as file:
        file.writelines(lines)

    return
