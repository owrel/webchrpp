<template>
    <main class="flex h-screen flex-col overflow-hidden bg-white text-zinc-900">
        <template v-if="active !== null">
            <header
                class="flex shrink-0 items-center justify-between gap-4 border-b border-zinc-200 px-4 py-2"
            >
                <div class="flex items-baseline gap-3">
                    <h1 class="text-lg font-bold">CHR++</h1>
                    <span class="text-sm text-zinc-600">
                        {{ active ? active.name : "no program" }}
                    </span>
                    <span
                        v-if="active"
                        class="rounded px-2 py-0.5 text-xs"
                        :class="
                            compiled
                                ? 'bg-emerald-100 text-emerald-700'
                                : 'bg-zinc-200 text-zinc-600'
                        "
                    >
                        {{ compiled ? "compiled" : "not compiled" }}
                    </span>
                </div>

                <div class="flex items-center gap-2">
                    <div class="relative flex" @click.stop>
                        <button
                            class="btn rounded-r-none border-r-0"
                            :disabled="busy || !active || !source.trim()"
                            @click="compile(false)"
                        >
                            Compile
                        </button>
                        <button
                            class="btn rounded-l-none px-2"
                            :disabled="busy || !active"
                            aria-label="Compile options"
                            :aria-expanded="compileMenuOpen"
                            @click="compileMenuOpen = !compileMenuOpen"
                        >
                            ▾
                        </button>

                        <div
                            v-if="compileMenuOpen"
                            class="absolute right-0 top-full z-20 mt-1 w-40 rounded border border-zinc-300 bg-white py-1 shadow-lg"
                        >
                            <button
                                class="block w-full px-3 py-1 text-left text-sm hover:bg-zinc-100 disabled:opacity-40"
                                :disabled="busy || !active || !source.trim()"
                                @click="compile(true)"
                            >
                                Compile fresh
                            </button>
                        </div>
                    </div>

                    <button
                        class="btn"
                        :disabled="busy || !active"
                        @click="reset"
                    >
                        Reset
                    </button>
                    <button
                        class="btn"
                        :disabled="busy || !active"
                        @click="showOptions = true"
                    >
                        Options
                    </button>
                </div>
            </header>

            <div class="min-h-0 flex-1">
                <Splitpanes>
                    <Pane :size="22" :min-size="15">
                        <LeftSidebar
                            :programs="programs"
                            :active-name="programsStore.activeName"
                            @create="showCreate = true"
                            @select="selectProgram"
                            @delete="deleteProgram"
                            @load-example="loadExample"
                            @post="post"
                        />
                    </Pane>

                    <Pane :size="50" :min-size="25">
                        <Splitpanes horizontal>
                            <Pane :size="85" :min-size="40">
                                <div class="flex h-full flex-col">
                                    <h2
                                        class="shrink-0 border-b border-zinc-200 px-3 py-2 text-xs font-semibold uppercase tracking-wide text-zinc-600"
                                    >
                                        Program
                                    </h2>
                                    <div class="flex min-h-0 flex-1">
                                        <div
                                            ref="sourceGutter"
                                            class="shrink-0 select-none overflow-hidden border-r border-zinc-200 bg-white px-2 py-3 text-right font-mono text-sm leading-5 text-zinc-400"
                                        >
                                            <div
                                                v-for="line in sourceLines"
                                                :key="line"
                                            >
                                                {{ line }}
                                            </div>
                                        </div>
                                        <textarea
                                            ref="sourceTextarea"
                                            v-model="source"
                                            spellcheck="false"
                                            wrap="off"
                                            class="program-source min-h-0 flex-1 resize-none p-3 font-mono text-sm leading-5 outline-none"
                                            placeholder="Enter program's here ..."
                                            @keydown="onProgramKeydown"
                                            @scroll="syncSourceScroll"
                                        />
                                    </div>
                                </div>
                            </Pane>

                            <Pane :size="15" :min-size="10">
                                <BottomPanel
                                    :definitions="definitions"
                                    :can-post="active !== null && !busy"
                                    @post="post"
                                />
                            </Pane>
                        </Splitpanes>
                    </Pane>

                    <Pane :size="28" :min-size="20">
                        <RightSidebar
                            :definitions="definitions"
                            :store-texts="storeTexts"
                            :trace="trace"
                            :can-clear="active !== null && !busy"
                            @clear-store="clearStore"
                        />
                    </Pane>
                </Splitpanes>
            </div>
        </template>

        <p
            v-if="error"
            class="absolute bottom-4 left-1/2 -translate-x-1/2 rounded border border-red-300 bg-red-50 px-4 py-2 text-sm text-red-700"
        >
            {{ error }}
        </p>

        <ProgramEntryModal
            v-if="showCreate"
            :existing-names="savedPrograms"
            @select="selectProgram"
            @create="createProgram"
        />

        <ProgramOptionsModal
            v-if="showOptions"
            :busy="busy"
            @close="showOptions = false"
            @clear-cache="clearCache"
        />
    </main>
</template>

<script setup lang="ts">
import { Pane, Splitpanes } from "splitpanes";
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";

import ProgramEntryModal from "../ProgramEntryModal.vue";
import BottomPanel from "./BottomPanel.vue";
import LeftSidebar from "./LeftSidebar.vue";
import ProgramOptionsModal from "./ProgramOptionsModal.vue";
import RightSidebar from "./RightSidebar.vue";
import {
    parseConstraintArgs,
    parseConstraintInstance,
} from "../../constraints";
import type { ConstraintDefinition } from "../../constraints";
import type { Example } from "../../examples";
import {
    createProgram as createProgramInStore,
    deleteProgram as deleteSavedProgram,
    listSavedPrograms,
    loadSavedProgram,
    openProgram,
} from "../../programs";
import type { ProgramOptions } from "../../stores/programs";
import { useProgramsStore } from "../../stores/programs";

const programsStore = useProgramsStore();

const programs = computed(() => programsStore.programs);
const active = computed(() => programsStore.active);

const source = ref("");
const sourceGutter = ref<HTMLDivElement | null>(null);
const sourceTextarea = ref<HTMLTextAreaElement | null>(null);
const sourceLines = computed(() => source.value.split("\n").length);
const storeTexts = ref<string[]>([]);
const definitions = ref<ConstraintDefinition[]>([]);
const trace = ref("");
const failed = ref<boolean | null>(null);
const compiled = ref(false);

const busy = ref(false);
const error = ref("");

const ERROR_TIMEOUT_MS = 5000;
let errorTimer: ReturnType<typeof setTimeout> | null = null;

const showCreate = ref(false);
const showOptions = ref(false);
const compileMenuOpen = ref(false);
const savedPrograms = ref<string[]>([]);

function current() {
    if (active.value === null) {
        throw new Error("Create a program first");
    }

    return active.value.program;
}

async function run(action: () => Promise<void>): Promise<void> {
    busy.value = true;
    error.value = "";

    try {
        await action();
    } catch (caught) {
        console.error(caught);
        error.value = caught instanceof Error ? caught.message : String(caught);
    } finally {
        busy.value = false;
    }
}

async function refresh(): Promise<void> {
    const program = current();

    storeTexts.value = await program.store_texts(false);

    if (compiled.value) {
        definitions.value =
            (await program.constraint_definitions()) as ConstraintDefinition[];
        trace.value = await program.get_traces();
        failed.value = await program.failed();
    }
}

function createProgram(options: ProgramOptions): void {
    createProgramInStore(programsStore, options);
    showCreate.value = false;
}

function selectProgram(name: string): void {
    openProgram(programsStore, name);
    showCreate.value = false;
}

function deleteProgram(name: string): void {
    run(async () => {
        await deleteSavedProgram(programsStore, name);
        await loadSavedPrograms();
    });
}

async function loadSavedPrograms(): Promise<void> {
    try {
        savedPrograms.value = await listSavedPrograms();
    } catch (caught) {
        console.error(caught);
        error.value = caught instanceof Error ? caught.message : String(caught);
    }
}

function loadActiveProgram(): void {
    run(async () => {
        if (active.value === null) {
            return;
        }

        const saved = await loadSavedProgram(active.value.name);

        if (saved === null) {
            source.value = "";
            return;
        }

        const program = current();

        source.value = saved.source;

        await program.parse_source(source.value);
        await program.compile_program(true);

        for (const text of saved.store) {
            const instance = parseConstraintInstance(text);
            await program.post_constraint(
                instance.name,
                parseConstraintArgs(instance.args),
            );
        }

        compiled.value = true;
        await refresh();
    });
}

function loadExample(example: Example): void {
    source.value = example.source;
}

function post(postings: { name: string; args: unknown[] }[]): void {
    run(async () => {
        const program = current();

        for (const posting of postings) {
            await program.post_constraint(posting.name, posting.args);
        }

        compiled.value = true;
        await refresh();
    });
}

function syncSourceScroll(event: Event): void {
    if (sourceGutter.value === null) {
        return;
    }

    sourceGutter.value.scrollTop = (
        event.target as HTMLTextAreaElement
    ).scrollTop;
}

function onProgramKeydown(event: KeyboardEvent): void {
    if (event.key !== "Enter" || !(event.ctrlKey || event.metaKey)) {
        return;
    }

    if (busy.value || active.value === null || !source.value.trim()) {
        return;
    }

    event.preventDefault();
    compile(false);
}

function compile(fresh: boolean): void {
    compileMenuOpen.value = false;

    run(async () => {
        const program = current();

        await program.clear_rules();
        await program.clear_constraints();
        await program.parse_source(source.value);
        await program.compile_program(!fresh);
        compiled.value = true;
        await refresh();
    });
}

function clearStore(): void {
    run(async () => {
        await current().clear_store();
        await refresh();
    });
}

function clearCache(): void {
    run(async () => {
        await current().clear_cache();

        compiled.value = false;
        storeTexts.value = [];
        failed.value = null;
        trace.value = "";
        showOptions.value = false;
    });
}

function reset(): void {
    run(async () => {
        const program = current();

        await program.clear_constraints();
        await program.clear_rules();

        source.value = "";
        storeTexts.value = [];
        definitions.value = [];
        trace.value = "";
        failed.value = null;
        compiled.value = false;
    });
}

watch(
    active,
    (entry) => {
        compiled.value = false;
        failed.value = null;
        storeTexts.value = [];
        definitions.value = [];
        trace.value = "";

        if (entry !== null) {
            loadActiveProgram();
        }
    },
    { immediate: true },
);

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

function onDocumentClick(): void {
    compileMenuOpen.value = false;
}

onMounted(() => {
    document.addEventListener("click", onDocumentClick);
    void loadSavedPrograms();
});
onBeforeUnmount(() => {
    document.removeEventListener("click", onDocumentClick);

    if (errorTimer !== null) {
        clearTimeout(errorTimer);
    }
});
</script>
