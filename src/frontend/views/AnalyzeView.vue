<script setup>
import axios from "axios";
import { ref, onMounted } from "vue";
import { useRoute } from "vue-router";

const original_file = ref(null);
const analysis = ref(null);
const algorithm = ref("YOLOv8");
const analysing = ref(false);
const route = useRoute();

onMounted(async () => {
    original_file.value = (await axios.get(`/api/files/${route.params.id}`)).data;
});

const analyze = async() => {
    analysing.value = true;

    axios.get(`/api/analyze/${route.params.id}?algorithm=${algorithm.value}`).then(function (response) {
        analysis.value = response.data;
        analysing.value = false;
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
                <option :value="`RTDETR`">RTDETR</option>
            </select>
            <button class="ui green button" @click="analyze()">Analyze</button>
        </div>

        <div class="ui hidden divider"></div>

        <div class="ui grid">
            <div class="eight wide column">
                <img class="ui centered fluid image" v-if="original_file" :src="original_file.secure_url">
            </div>
            <div class="eight wide column">
                <div class="ui active inverted dimmer" v-if="analysing">
                    <div class="ui text loader">Analysing...</div>
                </div>
                <img class="ui fluid image" v-if="analysis" :src="`/${analysis.predicted_file}`">
            </div>
        </div>
    </div>
</template>
