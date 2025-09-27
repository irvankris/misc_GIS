import math
import os
import requests
import itertools
import sqlite3
import time
import random



mbtilesku = "temp.mbtiles"
minsleep = 10 #milisecond
maxsleep = 100 #milisecond

# Example: Jakarta bounding box
#lat_min, lon_min = -6.3, 106.7   # SW corner
#lat_max, lon_max = -6.1, 106.9   # NE corner
#zoom_levels = [1,2,3,4,5,6,7,8,9,10,12, 13, 14,15,16,17,18]           # list of zoom levels to download


# example : bali bbox
# 114.3981570005,-8.889507451,115.7513636351,-8.0006771039

lat_min, lon_min = -8.9, 114.4   # SW corner
lat_max, lon_max = -8.0, 115.75   # NE corner
zoom_levels = [1,2,3,4,5,6,7,8,9,10,12, 13, 14,15, 16, 17, 18]           # list of zoom levels to download





'''
menggunakan python virtual env

python3 -m venv venv
source venv/bin/activate
pip show requests
pip show pillow
pip show osmium
pip install requests
pip install pillow
pip install osmium


#server openstreetmap public menerapkan USAGE POLICY, 
#untuk mencegah disedot terus menerus oleh manusia-culas-mau-enak-sendiri-dan-tidak-mau-kontribusi
#efek dari terkena USAGE POLICY adalah image PNG menjadi bukan render peta, tapi peringatan akan usage polocy,
#sehingga tiles menjadi tidak berguna. 
    "https://a.tile.openstreetmap.org/{z}/{x}/{y}.png",
    "https://b.tile.openstreetmap.org/{z}/{x}/{y}.png",
    "https://c.tile.openstreetmap.org/{z}/{x}/{y}.png",

#untuk itu, bangun dan gunakan self-hosted OSM tile server
    "http://192.168.168.122:8080/tile/{z}/{x}/{y}.png"

'''

TILE_SERVERS = [
    "http://127.0.0.1:8080/tile/{z}/{x}/{y}.png"
   

]

# Round-robin rotation
server_cycle = itertools.cycle(TILE_SERVERS)


'''
# Random sleep between 100 ms and 500 ms
sleep_ms = random.randint(minsleep, maxsleep)  # integer milliseconds
time.sleep(sleep_ms / 1000)           # convert to seconds




import imghdr
if imghdr.what(None, h=r.content) == "png":
    print("This is a PNG file!")
else:
    print("Not a PNG file.")

from PIL import Image
import io

try:
    img = Image.open(io.BytesIO(r.content))
    if img.format == "PNG":
        print("This is a PNG image!")
except Exception:
    print("Not a valid image.")

'''


def is_png(content: bytes) -> bool:
    # PNG files always start with these 8 bytes
    png_signature = b'\x89PNG\r\n\x1a\n'
    return content.startswith(png_signature)

def tile_exists(connnya, z, x, y):
    cursorini = connnya.cursor()

    # MBTiles uses TMS Y coordinates
    y_tms = (2**z - 1) - y

    cursorini.execute("""
        SELECT 1 FROM tiles
        WHERE zoom_level=? AND tile_column=? AND tile_row=?
        LIMIT 1;
    """, (z, x, y_tms))

    exists = cursorini.fetchone() is not None
    
    return exists


def write_tile(connnya, z, x, y, image_bytes):
    
    cursorini = connnya.cursor()

    max_y = 2**z - 1
    y_tms = max_y - y

    cursorini.execute("""
        INSERT OR REPLACE INTO tiles (zoom_level, tile_column, tile_row, tile_data)
        VALUES (?, ?, ?, ?);
    """, (z, x, y_tms, image_bytes))

    conn.commit()





# Convert lat/lon to OSM tile x,y at zoom level
def latlon_to_tile(lat, lon, zoom):
    lat_rad = math.radians(lat)
    n = 2.0 ** zoom
    x_tile = int((lon + 180.0) / 360.0 * n)
    y_tile = int((1.0 - math.log(math.tan(lat_rad) + 1 / math.cos(lat_rad)) / math.pi) / 2.0 * n)
    return x_tile, y_tile

def download_tiles(lat_min, lon_min, lat_max, lon_max, zoom_levels, connnya , out_dir="tiles"):
    os.makedirs(out_dir, exist_ok=True)
    

    for zoom in zoom_levels:
        # Bounding box corners to tile indices
        x_min, y_max = latlon_to_tile(lat_min, lon_min, zoom)
        x_max, y_min = latlon_to_tile(lat_max, lon_max, zoom)

        for x in range(min(x_min, x_max), max(x_min, x_max) + 1):
            print("target z = ", zoom_levels," target x= ",x_min," to ",x_max," target y= ",y_min," to ",y_max )
            for y in range(min(y_min, y_max), max(y_min, y_max) + 1):
                #fix URL    
                #url = f"https://tile.openstreetmap.org/{zoom}/{x}/{y}.png"

                #rotate server URL

                
                url_template = next(server_cycle)
                url = url_template.format(z=zoom, x=x, y=y)


                #z_dir = os.path.join(out_dir, str(zoom), str(x))
                #os.makedirs(z_dir, exist_ok=True)
                #file_path = os.path.join(z_dir, f"{y}.png")
                
                #print(" z = ", zoom,"  x = ",x ,"  y = ",y )
                #print(url) 


                # Example usage
                if tile_exists(connnya, zoom, x, y):
                    print("z = ", zoom,"  x = ",x ,"  y = ",y ," Tile exists!")
                else:
                    print("z = ", zoom,"  x = ",x ,"  y = ",y ," Tile does not exist.")

                    sleep_ms = random.randint(minsleep, maxsleep)  # integer milliseconds
                    time.sleep(sleep_ms / 1000)           # convert to seconds

                    try:
                        r = requests.get(url, timeout=10)
                        r.raise_for_status()

                        '''
                        # simpan tiles ke local
                        with open(file_path, "wb") as f:
                        f.write(r.content)
                        '''
                        if is_png(r.content):
                            write_tile(connnya, zoom, x, y, r.content)

                        print(f"Downloaded {url}")
                    except Exception as e:
                        print(f"Failed {url}: {e}")                   


                
                   

                '''
                if not os.path.exists(file_path):
                    try:
                        r = requests.get(url, timeout=10)
                        r.raise_for_status()
                        with open(file_path, "wb") as f:
                            f.write(r.content)
                        print(f"Downloaded {url}")
                    except Exception as e:
                        print(f"Failed {url}: {e}")
                '''
                        






conn = sqlite3.connect(mbtilesku)





download_tiles(lat_min, lon_min, lat_max, lon_max, zoom_levels, conn,"tiles" )

conn.close()



