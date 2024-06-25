<script setup>
import axios from "axios";
import { ref, onMounted } from "vue";

const file = ref(null);
const files = ref(null);
const uploading = ref(false);

onMounted(async () => {
    files.value = (await axios.get(`${import.meta.env.VITE_OBJECT_DETECTOR_SERVICE_URL}/api/files`)).data;
});

const upload = async() => {
    if(file.value.files[0]) {
        uploading.value = true;

        const formData = new FormData();
        formData.append("file", file.value.files[0]);

        axios.post(`${import.meta.env.VITE_OBJECT_DETECTOR_SERVICE_URL}/api/files`, formData).then(function(response) {
            uploading.value = false;
            files.value = [response.data, ...files.value];
        });
    }
};

const destroy_file = async(asset_id) => {
    if(confirm("Are you sure?")) {
        await axios.delete(`${import.meta.env.VITE_OBJECT_DETECTOR_SERVICE_URL}/api/files/${asset_id}`);
        files.value = files.value.filter(file => file.asset_id !== asset_id);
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
                <p>Upload new or select from the list to perform the analysis.</p>
                Supported MIME Types: image/png, image/jpg, image/jpeg, image/webp, video/avi, video/mkv, video/mp4
            </div>
        </div>

        <div class="ui hidden divider"></div>

        <div class="ui file input">
            <input type="file" ref="file" accept="image/png,image/jpg,image/jpeg,image/webp,video/avi,video/mkv,video/mp4" />
            <button class="ui primary button" :class="{ loading: uploading }" @click="upload()">Upload</button>
        </div>

        <div class="ui hidden divider"></div>

        <div class="ui placeholder segment" v-if="files && !files.length">
            <div class="ui icon header">
                <i class="file outline icon"></i>
                No files are uploaded yet.
            </div>
        </div>

        <div class="ui four stackable cards" v-if="!files">
            <div class="ui card" v-for="i in 4">
                <div class="image">
                    <div class="ui placeholder">
                        <div class="square image"></div>
                    </div>
                </div>
                <div class="content">
                    <div class="ui placeholder">
                        <div class="meta">
                            <div class="line"></div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div class="ui four stackable cards" v-if="files && files.length">
            <div class="ui card" v-for="item in files">
                <div class="image" v-if="item.resource_type === 'image'">
                    <img :src="item.secure_url">
                </div>
                <video
                    muted
                    controls
                    :src="item.secure_url"
                    v-if="item.resource_type === 'video'"
                    style="height: auto; width: 100%;">
                </video>
                <div class="content">
                    <div class="ui small feed">
                        <div class="event">
                            <div class="content">
                                <div class="summary">
                                    File Id: {{ item.asset_id }}
                                </div>
                            </div>
                        </div>
                        <div class="event">
                            <div class="content">
                                <div class="summary">
                                    File Type: {{ item.resource_type }}
                                </div>
                            </div>
                        </div>
                        <div class="event">
                            <div class="content">
                                <div class="summary">
                                    File Extension: {{ item.format }}
                                </div>
                            </div>
                        </div>
                        <div class="event">
                            <div class="content">
                                <div class="summary">
                                    Uploaded At: {{ item.created_at }}
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="extra content">
                    <div class="ui two buttons">
                        <button type="button" class="ui basic green button" @click="$router.push({ name: 'analyze', params: { id: item.asset_id }})">Select</button>
                        <button type="button" class="ui basic red button" @click="destroy_file(item.asset_id)">Discard</button>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>
