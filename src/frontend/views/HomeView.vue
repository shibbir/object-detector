<script setup>
import axios from "axios";
import { ref, onMounted } from "vue";

const file = ref(null);
const files = ref([]);

const upload = async() => {
    if(file.value.files[0]) {
        const formData = new FormData();
        formData.append('file', file.value.files[0]);

        try {
            const response = await axios.post("/api/files", formData);
            files.value = [response.data, ...files.value];
        } catch(err) {
            console.error(err);
        }
    }
};

const destroy_file = async(asset_id) => {
    if(confirm("Are you sure?")) {
        try {
            await axios.delete(`/api/files/${asset_id}`);
            files.value = files.value.filter(file => file.asset_id !== asset_id);
        } catch(err) {
            console.error(err);
        }
    }
};

onMounted(async () => {
    files.value = (await axios.get("/api/files")).data.resources;
});
</script>

<template>
    <div class="ui raised segment">
        <h3 class="ui header">Upload new or select from the list below to perform the analysis.</h3>

        <div class="ui hidden divider"></div>

        <div class="ui file input">
            <input type="file" ref="file" />
            <button class="ui primary button" @click="upload()">Upload</button>
        </div>

        <div class="ui hidden divider"></div>

        <div class="ui placeholder segment" v-if="!files.length">
            <div class="ui icon header">
                <i class="file outline icon"></i>
                No files are uploaded yet.
            </div>
        </div>

        <div class="ui four stackable cards" v-if="files.length">
            <div class="ui card" v-for="item in files">
                <div class="ui image">
                    <img v-bind:src="item.secure_url">
                </div>
                <div class="content">
                    <div class="meta">
                        Uploaded At: {{ item.created_at }}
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
