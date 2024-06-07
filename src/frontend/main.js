import "cloudinary-video-player/cld-video-player.min.css";
import "fomantic-ui-css/semantic.min.css";

import { createApp } from "vue";
import App from "./App.vue";
import router from "./router.js";

const app = createApp(App);

app.use(router);

app.mount("#app");
