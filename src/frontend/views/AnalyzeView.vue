<script setup>
import axios from "axios";
import { ref, onMounted } from "vue";
import { useRoute } from "vue-router";

const analysis = ref(null);
const route = useRoute();

onMounted(async () => {
    analysis.value = (await axios.get(`/api/analyze/${route.params.id}?model_type=yolov8n.pt`)).data;
});
</script>

<template>
    <div class="ui raised segment">
        <h3 class="ui header">Analyze the selected file with yolov8n.pt model</h3>

        <div class="ui hidden divider"></div>

        <div class="ui active inverted dimmer" v-if="!analysis">
            <div class="ui text loader">Analysing...</div>
        </div>

        <div class="ui grid" v-if="analysis">
            <div class="eight wide column">
                <img class="ui fluid image" :src="analysis.original_file">
            </div>
            <div class="eight wide column">
                <img class="ui fluid image" :src="`/${analysis.predicted_file}`">
            </div>
        </div>
    </div>
</template>
