<script setup>
import axios from "axios";
import { useRoute } from "vue-router";
import { ref, onMounted, reactive } from "vue";

const route = useRoute();
const original_file = ref(null);
const analysis = ref(null);
const analysing = ref(false);
const file = ref(null);
const algorithm = ref(null);
const model = ref(null);
const conf = ref(0.5);
const iou = ref(0.5);

const pie_chart = reactive({
    chart: { type: "pie" },
    title: { text: "Object Classification" },
    series: [{
        name: "Confidence Score",
        data: []
    }],
    credits: { enabled: false },
    legend: { enabled: false }
});

const bar_chart = reactive({
    chart: { type: "bar" },
    title: { text: "Object Classification with Confidence Score" },
    xAxis: {
        categories: [],
        title: {
            text: null
        },
        gridLineWidth: 1,
        lineWidth: 0
    },
    yAxis: {
        min: 0,
        title: {
            text: "Probability",
            align: "high"
        },
        labels: {
            overflow: "justify"
        },
        gridLineWidth: 0
    },
    plotOptions: {
        bar: {
            borderRadius: "50%",
            dataLabels: {
                enabled: true
            },
            groupPadding: 0
        }
    },
    series: [{
        name: "Confidence Score",
        data: []
    }],
    credits: { enabled: false },
    legend: { enabled: false }
});

const algorithms = [
    {
        value: "YOLOv8",
        label: "YOLOv8 (You Only Look Once)",
        models: [
            { label: "YOLOv8n", value: "yolov8n.pt" },
            { label: "YOLOv8s", value: "yolov8s.pt" },
            { label: "YOLOv8m", value: "yolov8m.pt" },
            { label: "YOLOv8l", value: "yolov8l.pt" },
            { label: "YOLOv8x", value: "yolov8x.pt" },
            { label: "Custom", value: "yolo-custom" }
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

        pie_chart.series[0].data = [];
        bar_chart.xAxis.categories = [];
        bar_chart.series[0].data = [];

        data.predictions.forEach(p => {
            pie_chart.series[0].data.push({
                name: p.object_type,
                y: p.probability
            });

            bar_chart.xAxis.categories.push(p.object_type);
            bar_chart.series[0].data.push(p.probability);
        });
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
            <div class="ui file input" v-if="model === 'yolo-custom'">
                <input type="file" ref="file" accept=".pt">
            </div>
            <div class="ui hidden divider"></div>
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

    <template v-if="!analysing && analysis">
        <div class="ui raised segment">
            <highcharts :options="pie_chart"></highcharts>
        </div>

        <div class="ui raised segment">
            <highcharts :options="bar_chart"></highcharts>
        </div>
    </template>
</template>
