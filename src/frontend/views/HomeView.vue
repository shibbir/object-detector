<script setup>
import axios from "axios";
import { ref, onMounted, nextTick } from "vue";
import cloudinary from "cloudinary-video-player";

const file = ref(null);
const files = ref(null);

onMounted(async () => {
    files.value = (await axios.get("/api/files")).data;

    await nextTick();

    cloudinary.videoPlayers(".cld-video-player", {
        cloudName: import.meta.env.VITE_CLOUDINARY_CLOUD_NAME,
        muted: true,
        showLogo: false,
        hideContextMenu: true,
        cloudinaryAnalytics: false
    });
});

const upload = async() => {
    if(file.value.files[0]) {
        const formData = new FormData();
        formData.append("file", file.value.files[0]);

        axios.post("/api/files", formData).then(function(response) {
            files.value = [response.data, ...files.value];
        });
    }
};

const destroy_file = async(asset_id) => {
    if(confirm("Are you sure?")) {
        await axios.delete(`/api/files/${asset_id}`);
        files.value = files.value.filter(file => file.asset_id !== asset_id);
    }
};
</script>

<template>
    <div class="ui raised segment">
        <h3 class="ui header">Upload new or select from the list to perform the analysis.</h3>

        <div class="ui hidden divider"></div>

        <div class="ui file input">
            <input type="file" ref="file" accept="image/png,image/jpg,image/jpeg,image/webp,video/avi,video/mkv,video/mp4" />
            <button class="ui primary button" @click="upload()">Upload</button>
        </div>
        <div class="ui info small message">
            <div class="header">
                Supported MIME Types: image/png, image/jpg, image/jpeg, image/webp, video/avi, video/mkv, video/mp4
            </div>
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
                <div class="image">
                    <img :src="item.secure_url" v-if="item.resource_type === 'image'">
                    <video
                        controls
                        class="cld-video-player cld-fluid"
                        :data-cld-public-id="item.public_id"
                        v-if="item.resource_type === 'video'">
                    </video>
                </div>
                <div class="content">
                    <div class="ui small feed">
                        <div class="event">
                            <div class="content">
                                <div class="summary">
                                    Media Type: {{ item.resource_type }}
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
                        <button type="button" class="ui basic green button" @click="$router.push({ name: 'analyze', params: { id: item.asset_id }})">Analyze</button>
                        <button type="button" class="ui basic red button" @click="destroy_file(item.asset_id)">Discard</button>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>
