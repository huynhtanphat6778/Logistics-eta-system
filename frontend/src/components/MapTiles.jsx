import { TileLayer } from "react-leaflet";

export default function MapTiles() {
  return (
    <TileLayer
      attribution={'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'}
      url="https://tile.openstreetmap.de/{z}/{x}/{y}.png"
    />
  );
}
