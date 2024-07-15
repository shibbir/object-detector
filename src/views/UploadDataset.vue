<script setup>
import axios from "axios";
import { ref, onMounted } from "vue";

const file = ref(null);
const files = ref(null);
const uploading = ref(false);

onMounted(async () => {
    files.value = (await axios.get(`${import.meta.env.VITE_OBJECT_DETECTOR_SERVICE_URL}/api/datasets`)).data;
});

const upload = async() => {
    if(file.value.files[0]) {
        uploading.value = true;

        const formData = new FormData();
        formData.append("file", file.value.files[0]);

        axios.post(`${import.meta.env.VITE_OBJECT_DETECTOR_SERVICE_URL}/api/datasets`, formData).then(function(response) {
            uploading.value = false;
            files.value = [response.data, ...files.value];
        });
    }
};
</script>

<template>
    <h2 class="ui top attached header">
        <i class="robot icon"></i>
        <div class="content">Object Detector</div>
    </h2>

    <div class="ui attached raised segment">
        <div class="ui info small message">
            <div class="header">
                <p>Upload new dataset to train model. Supported MIME Types: application/zip</p>
            </div>
        </div>

        <div class="ui hidden divider"></div>

        <div class="ui file input">
            <input type="file" ref="file" accept="application/zip" />
            <button class="ui primary button" :class="{ loading: uploading }" @click="upload()">Upload</button>
        </div>

        <div class="ui hidden divider"></div>

        <div class="ui placeholder segment" v-if="files && !files.length">
            <div class="ui icon header">
                <i class="file outline icon"></i>
                No files are uploaded yet.
            </div>
        </div>

        <div v-if="files && files.length">
            <h2 class="ui header">Avaliable Datasets</h2>

            <div class="ui list" >
                <div class="item" v-for="item in files">
                    <i class="folder icon"></i>
                    <div class="content">
                        <div class="header">{{ item }}</div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>
