<script setup>
import axios from "axios";
import { useRoute } from "vue-router";
import { ref, onMounted } from "vue";

const route = useRoute();
const original_file = ref(null);
const analysis = ref(null);
const analysing = ref(false);
const file = ref(null);
const algorithm = ref(null);
const model = ref(null);
const conf = ref(0.5);
const iou = ref(0.5);

const algorithms = [
    {
        value: "YOLOv8",
        label: "YOLOv8",
        models: [
            { label: "YOLOv8n", value: "yolov8n.pt" },
            { label: "YOLOv8s", value: "yolov8s.pt" },
            { label: "YOLOv8m", value: "yolov8m.pt" },
            { label: "YOLOv8l", value: "yolov8l.pt" },
            { label: "YOLOv8x", value: "yolov8x.pt" },
            { label: "Custom Pre-Trained Model", value: "yolo-custom" }
        ]
    },
    {
        value: "YOLOv9",
        label: "YOLOv9",
        models: [
            { label: "YOLOv9t", value: "yolov9t.pt" },
            { label: "YOLOv9s", value: "yolov9s.pt" },
            { label: "YOLOv9m", value: "yolov9m.pt" },
            { label: "YOLOv9c", value: "yolov9c.pt" },
            { label: "YOLOv9e", value: "yolov9e.pt" }
        ]
    },
    {
        value: "YOLOv10",
        label: "YOLOv10",
        models: [
            { label: "YOLOv10n", value: "yolov10n.pt" },
            { label: "YOLOv10s", value: "yolov10s.pt" },
            { label: "YOLOv10m", value: "yolov10m.pt" },
            { label: "YOLOv10l", value: "yolov10l.pt" },
            { label: "YOLOv10x", value: "yolov10x.pt" }
        ]
    },
    {
        value: "YOLO11",
        label: "YOLO11",
        models: [
            { label: "YOLO11n", value: "yolo11n.pt" },
            { label: "YOLO11s", value: "yolo11s.pt" },
            { label: "YOLO11m", value: "yolo11m.pt" },
            { label: "YOLO11l", value: "yolo11l.pt" },
            { label: "YOLO11x", value: "yolo11x.pt" }
        ]
    },
    {
        value: "RT-DETR",
        label: "RT-DETR (Realtime Detection Transformer)",
        models: [
            { label: "RT-DETR Large", value: "rtdetr-l.pt" },
            { label: "RT-DETR Extra-Large", value: "rtdetr-x.pt" }
        ]
    },
    {
        value: "YOLO-World",
        label: "YOLO-World (Real-Time Open-Vocabulary Object Detection)",
        models: [
            { label: "YOLOv8s-worldv2", value: "yolov8s-worldv2.pt" },
            { label: "YOLOv8m-worldv2", value: "yolov8m-worldv2.pt" },
            { label: "YOLOv8l-worldv2", value: "yolov8l-worldv2.pt" },
            { label: "YOLOv8x-worldv2", value: "yolov8x-worldv2.pt" }
        ]
    }
];

onMounted(async () => {
    original_file.value = (await axios.get(`${import.meta.env.VITE_OBJECT_DETECTOR_SERVICE_URL}/api/files/${route.params.id}`)).data;
});

const analyze = async() => {
    if(!algorithm.value || !model.value) return;

    analysing.value = true;
    analysis.value = null;

    const formData = new FormData();
    formData.append("algorithm", algorithm.value);
    formData.append("model_type", model.value);
    formData.append("conf", conf.value);
    formData.append("iou", iou.value);

    if(file.value) formData.append("file", file.value.files[0]);

    axios.post(`${import.meta.env.VITE_OBJECT_DETECTOR_SERVICE_URL}/api/analyze/${route.params.id}`, formData).then(async ({ data }) => {
        analysis.value = data;
        analysing.value = false;
    });
};
</script>

<template>
    <h2 class="ui top attached header">
        <i class="robot icon"></i>
        <div class="content">Object Detector</div>
    </h2>

    <div class="ui raised attached segment">
        <div class="ui message positive">
            <div class="content">
                <p>Please select from a pretrained model below for the analysis.</p>
            </div>
        </div>

        <div class="ui hidden divider"></div>

        <div class="ui grid">
            <div class="four wide column" v-for="x in algorithms">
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
            <div class="ui file input" v-if="model === 'yolo-custom'">
                <input type="file" ref="file" accept=".pt">
            </div>
        </div>

        <div class="ui hidden divider"></div>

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
                <div class="field">
                    <button type="button" class="ui green button" :disabled="!model" @click="analyze">Analyze</button>
                    <button type="button" class="ui button">Reset</button>
                </div>
            </div>
        </div>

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
                <img class="ui fluid image" v-if="!analysing && analysis && analysis.resource_type === 'image'" :src="`${analysis.output_file}`">
                <video
                    muted
                    controls
                    class="ui container"
                    :src="analysis.output_file"
                    v-if="!analysing && analysis && analysis.resource_type === 'video'">
                </video>
            </div>
        </div>
    </div>
</template>
