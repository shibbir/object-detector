import { createRouter, createWebHistory  } from "vue-router";
import HomeView from "./views/HomeView.vue";
import AnalyzeView from "./views/AnalyzeView.vue";
import UploadDataset from "./views/UploadDataset.vue";

const router = createRouter({
    history: createWebHistory(),
    routes: [
        {
            path: "/",
            component: HomeView
        },
        {
            name: "analyze",
            path: "/analyze/:id",
            component: AnalyzeView
        },
        {
            name: "upload-dataset",
            path: "/upload-dataset",
            component: UploadDataset
        }
    ]
})

export default router;
