import { createRouter, createWebHistory  } from "vue-router";
import HomeView from "./views/HomeView.vue";
import AnalyzeView from "./views/AnalyzeView.vue";

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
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
