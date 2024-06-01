<script setup>
import axios from "axios";
import { ref, onMounted } from "vue";

const file = ref(null);

onMounted(async () => {
    file.value = (await axios.get("/api/files?public_id=autonomous_driving/it2wrwk65lqbis34ygyi")).data;
});
</script>

<template>
    <div class="ui raised segment">
        <h3 class="ui header">Analyze the selected file</h3>

        <div class="ui hidden divider"></div>

        <div class="ui grid">
            <div class="six wide column">
                <img class="ui fluid image" :src="file.secure_url">
            </div>
            <div class="six wide column">
                <img class="ui fluid image" :src="file.secure_url">
            </div>
        </div>
    </div>
</template>
