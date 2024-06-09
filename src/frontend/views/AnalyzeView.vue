<script setup>
import axios from "axios";
import { useRoute } from "vue-router";
import { ref, onMounted } from "vue";

const route = useRoute();
const original_file = ref(null);
const analysis = ref(null);
const analysing = ref(false);
const algorithm = ref(null);
const model = ref(null);
const conf = ref(0.5);
const iou = ref(0.5);

const algorithms = [
    {
        value: "YOLOv8",
        label: "YOLOv8 (You Only Look Once)",
        models: [
            { label: "YOLOv8n", value: "yolov8n" },
            { label: "YOLOv8s", value: "yolov8s" },
            { label: "YOLOv8m", value: "yolov8m" },
            { label: "YOLOv8l", value: "yolov8l" },
            { label: "YOLOv8x", value: "yolov8x" }
        ]
    },
    {
        value: "RT-DETR",
        label: "RT-DETR (Realtime Detection Transformer)",
        models: [
            { label: "RT-DETR Large", value: "rtdetr-l" },
            { label: "RT-DETR Extra-Large", value: "rtdetr-x" }
        ]
    },
    {
        value: "YOLO-World",
        label: "YOLO-World (Real-Time Open-Vocabulary Object Detection)",
        models: [
            { label: "YOLOv8s-worldv2", value: "yolov8s-worldv2" },
            { label: "YOLOv8m-worldv2", value: "yolov8m-worldv2" },
            { label: "YOLOv8l-worldv2", value: "yolov8l-worldv2" },
            { label: "YOLOv8x-worldv2", value: "yolov8x-worldv2" }
        ]
    }
];

onMounted(async () => {
    original_file.value = (await axios.get(`/api/files/${route.params.id}`)).data;
});

const analyze = async() => {
    if(!algorithm.value || !model.value) return;

    analysing.value = true;
    analysis.value = null;

    axios.get(`/api/analyze/${route.params.id}?algorithm=${algorithm.value}&model_type=${model.value}&conf=${conf.value}&iou=${iou.value}`).then(async ({ data }) => {
        analysis.value = data;
        analysing.value = false;
    });
};
</script>

<template>
    <div class="ui raised segment">
        <div class="ui compact message positive icon" v-if="original_file">
            <i class="icon" :class="original_file.resource_type === 'image' ? 'image' : 'video'"></i>
            <div class="content">
                <p>File Id: <b>{{ original_file.asset_id }}</b></p>
                <p>File Type: <b>{{ original_file.resource_type }}</b></p>
                <p>File Extension: <b>{{ original_file.format }}</b></p>
            </div>
        </div>

        <div class="ui hidden divider"></div>

        <div class="ui grid">
            <div class="five wide column" v-for="x in algorithms">
                <div class="ui form">
                    <div class="grouped fields">
                        <label>{{ x.label }}</label>
                        <div class="field" v-for="xx in x.models">
                            <div class="ui radio checkbox" :class="{ checked: model === xx.value }">
                                <input type="radio" class="hidden" :checked="model === xx.value">
                                <label @click="algorithm=x.value; model=xx.value;">{{ xx.label }}</label>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div class="ui form">
            <div class="fields">
                <div class="field">
                    <div class="ui labeled input">
                        <div class="ui label">Confidence Threshold</div>
                        <select class="ui dropdown" v-model="conf">
                            <option :value="i" v-for="i in [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]">{{ i }}</option>
                        </select>
                    </div>
                </div>
                <div class="field">
                    <div class="ui labeled input">
                        <div class="ui label">Intersection Over Union</div>
                        <select class="ui dropdown" v-model="iou">
                            <option :value="i" v-for="i in [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]">{{ i }}</option>
                        </select>
                    </div>
                </div>
            </div>
        </div>

        <div class="ui hidden divider"></div>

        <button type="button" class="ui green button" :disabled="!model" @click="analyze">Analyze</button>
        <button type="button" class="ui button">Reset</button>

        <div class="ui hidden divider"></div>

        <div class="ui grid">
            <div class="eight wide column">
                <img class="ui fluid image" v-if="original_file && original_file.resource_type === 'image'" :src="original_file.secure_url">
                <video
                    muted
                    controls
                    class="ui container"
                    :src="original_file.secure_url"
                    v-if="original_file && original_file.resource_type === 'video'">
                </video>
            </div>
            <div class="eight wide column">
                <div class="ui placeholder segment" v-if="!analysis || analysing" style="min-height: 100%;">
                    <div class="ui icon header">
                        <template v-if="!analysing"><i class="search icon"></i>Analyze against a pretrained model from any of the algorithm above</template>
                        <template v-if="analysing"><i class="cog loading icon"></i>Analysing...</template>
                    </div>
                </div>
                <img class="ui fluid image" v-if="!analysing && analysis && analysis.resource_type === 'image'" :src="`/${analysis.predicted_file}`">
                <video
                    muted
                    controls
                    class="ui container"
                    :src="analysis.predicted_file"
                    v-if="!analysing && analysis && analysis.resource_type === 'video'">
                </video>
            </div>
        </div>
    </div>
</template>
