import cv2
import os
from dotenv import load_dotenv
from inference_sdk import InferenceHTTPClient
from inference_sdk.webrtc import WebcamSource, StreamConfig, VideoMetadata

cup_center_x = 0
cup_center_y = 0
cup_height = 0.117


load_dotenv()

client = InferenceHTTPClient.init(
    api_url="http://localhost:9001",
    api_key=os.getenv("API_KEY")
)

#camera resolution
source = WebcamSource(resolution=(640, 480))

#stream config
config = StreamConfig(
    stream_output=["output_image"],
    data_output=["count_objects","predictions"],
    processing_timeout=3600 #60 minutes
)

session = client.webrtc.stream(
    source=source,
    workflow="detect-count-and-visualize",
    workspace="jamess-workspace-ackv9",
    image_input="image",
    config=config
)

#incoming video frames
@session.on_frame
def show_frame(frame, metadata):
    global cup_center_x, cup_center_y
    
    if cup_center_x != 0 and cup_center_y != 0:
        #drawn at center of cup
        cv2.circle(frame, (cup_center_x, cup_center_y), radius=8, color=(255, 0, 0), thickness=-1)
    
    #drawn at center of camera video
    cv2.circle(frame, (320, 240), radius=8, color=(0, 255, 0), thickness=-1)
        
    cv2.imshow("Workflow Output", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        session.close()

@session.on_data()
def on_data(data: dict, metadata: VideoMetadata):
    global cup_center_x, cup_center_y
    
    raw_node_data = data.get("predictions", {})    
    if isinstance(raw_node_data, dict) and "predictions" in raw_node_data:
        cup_list = raw_node_data["predictions"]
    elif isinstance(raw_node_data, list):
        cup_list = raw_node_data
    else:
        cup_list = []
    
    if len(cup_list) > 0:
        pred = cup_list[0]        
        cup_center_x = int(pred["x"])
        cup_center_y = int(pred["y"])
    else:
        cup_center_x = 0
        cup_center_y = 0
        
    print(f"Frame {metadata.frame_id}: Center({cup_center_x}, {cup_center_y})")

session.run()