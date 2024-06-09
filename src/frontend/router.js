import { createRouter, createWebHashHistory  } from "vue-router";
import HomeView from "./views/HomeView.vue";
import AnalyzeView from "./views/AnalyzeView.vue";

const router = createRouter({
    history: createWebHashHistory(),
    routes: [
        {
            path: "/",
            component: HomeView
        },
        {
            name: "analyze",
            path: "/analyze/:id",
            component: AnalyzeView
        }
    ]
})

export default router;
