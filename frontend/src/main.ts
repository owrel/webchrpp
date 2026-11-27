import { createApp } from "vue";
import { createPinia } from "pinia";
import { configureConnector } from "seemlessts";
import "splitpanes/dist/splitpanes.css";

import App from "./App.vue";

import "./style.css";

const protocol = location.protocol === "https:" ? "wss" : "ws";
configureConnector({ url: `${protocol}://${location.host}/ws` });

const app = createApp(App);

app.use(createPinia());

app.mount("#app");
