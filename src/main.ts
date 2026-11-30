// Fonts are bundled with the app so it makes no external requests
import "@fontsource/titan-one/400.css";
import "@fontsource/fredoka/400.css";
import "@fontsource/fredoka/500.css";
import "@fontsource/fredoka/600.css";
import "@fontsource/fredoka/700.css";
import "./styles.css";
import { Game } from "./game";

window.addEventListener("load", () => new Game().init());
