import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/hs-coburg.de/nir2097s/nir_ws/src/obstacle_detection/install/obstacle_detector'
