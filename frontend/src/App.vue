<template>
    <Editor v-if="active !== null" />
    <main
        v-else
        class="flex h-screen flex-col overflow-hidden bg-white text-zinc-900"
    >
        <ProgramEntryModal
            :existing-names="savedPrograms"
            @select="loadSavedProgram"
            @create="createProgram"
        />

        <p
            v-if="error"
            class="absolute bottom-4 left-1/2 -translate-x-1/2 rounded border border-red-300 bg-red-50 px-4 py-2 text-sm text-red-700"
        >
            {{ error }}
        </p>
    </main>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";

import ProgramEntryModal from "./views/ProgramEntryModal.vue";
import Editor from "./views/editor/Editor.vue";
import {
    createProgram as createProgramInStore,
    listSavedPrograms,
    openProgram,
} from "./programs";
import type { ProgramOptions } from "./stores/programs";
import { useProgramsStore } from "./stores/programs";

const programsStore = useProgramsStore();

const STORAGE_KEY = "activeProgram";

const active = computed(() => programsStore.active);
const savedPrograms = ref<string[]>([]);
const error = ref("");

const ERROR_TIMEOUT_MS = 5000;
let errorTimer: ReturnType<typeof setTimeout> | null = null;

async function loadSavedPrograms(): Promise<void> {
    try {
        savedPrograms.value = await listSavedPrograms();
    } catch (caught) {
        console.error(caught);
        error.value = caught instanceof Error ? caught.message : String(caught);
    }
}

function loadSavedProgram(name: string): void {
    openProgram(programsStore, name);
}

function createProgram(options: ProgramOptions): void {
    createProgramInStore(programsStore, options);
}

watch(active, (entry) => {
    if (entry === null) {
        localStorage.removeItem(STORAGE_KEY);
        void loadSavedPrograms();
    } else {
        localStorage.setItem(STORAGE_KEY, entry.name);
    }
});

watch(error, (message) => {
    if (errorTimer !== null) {
        clearTimeout(errorTimer);
        errorTimer = null;
    }

    if (message === "") {
        return;
    }

    errorTimer = setTimeout(() => {
        error.value = "";
        errorTimer = null;
    }, ERROR_TIMEOUT_MS);
});

onBeforeUnmount(() => {
    if (errorTimer !== null) {
        clearTimeout(errorTimer);
    }
});

onMounted(async () => {
    const storedName = localStorage.getItem(STORAGE_KEY);

    await loadSavedPrograms();

    if (storedName === null || storedName === "") {
        return;
    }

    if (!savedPrograms.value.includes(storedName)) {
        return;
    }

    loadSavedProgram(storedName);
});
</script>
