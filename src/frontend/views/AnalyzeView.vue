<script setup>
import axios from "axios";
import { useRoute } from "vue-router";
import { ref, onMounted, nextTick } from "vue";
import cloudinary from "cloudinary-video-player";

const original_file = ref(null);
const analysis = ref(null);
const algorithm = ref("YOLOv8");
const analysing = ref(false);
const route = useRoute();

onMounted(async () => {
    original_file.value = (await axios.get(`/api/files/${route.params.id}`)).data;

    await nextTick();

    if(original_file.value.resource_type === "video") {
        cloudinary.videoPlayer("original_player", {
            cloudName: import.meta.env.VITE_CLOUDINARY_CLOUD_NAME,
            muted: true,
            showLogo: false,
            hideContextMenu: true,
            cloudinaryAnalytics: false
        });
    }
});

const analyze = async() => {
    analysing.value = true;

    axios.get(`/api/analyze/${route.params.id}?algorithm=${algorithm.value}`).then(async ({ data }) => {
        analysis.value = data;
        analysing.value = false;
        await nextTick();

        if(analysis.value.resource_type === "video") {
            cloudinary.videoPlayer("player", {
                cloudName: import.meta.env.VITE_CLOUDINARY_CLOUD_NAME,
                muted: true,
                showLogo: false,
                hideContextMenu: true,
                cloudinaryAnalytics: false,
                source: data.predicted_file
            });
        }
    });
};
</script>

<template>
    <div class="ui raised segment">
        <h3 class="ui header">Analyze the selected file</h3>

        <div class="ui hidden divider"></div>

        <div class="ui labeled input">
            <div class="ui label">Object Detection Algorithm</div>
            <select class="ui dropdown" v-model="algorithm">
                <option :value="`YOLOv8`">YOLOv8</option>
                <option :value="`RT-DETR`">RT-DETR</option>
                <option :value="`YOLO-World`">YOLO-World</option>
            </select>
            <button class="ui green button" @click="analyze()">Analyze</button>
        </div>

        <div class="ui hidden divider"></div>

        <div class="ui grid">
            <div class="eight wide column">
                <img class="ui centered fluid image" v-if="original_file && original_file.resource_type === 'image'" :src="original_file.secure_url">
                <video
                    id="original_player"
                    controls
                    class="cld-video-player cld-fluid"
                    :data-cld-public-id="original_file.public_id"
                    v-if="original_file && original_file.resource_type === 'video'">
                </video>
            </div>
            <div class="eight wide column">
                <div class="ui active inverted dimmer" v-if="analysing">
                    <div class="ui text loader">Analysing...</div>
                </div>
                <img class="ui fluid image" v-if="analysis && analysis.resource_type === 'image'" :src="`/${analysis.predicted_file}`">
                <video
                    id="player"
                    controls
                    class="cld-video-player cld-fluid"
                    v-if="analysis && analysis.resource_type === 'video'">
                </video>
            </div>
        </div>
    </div>
</template>
