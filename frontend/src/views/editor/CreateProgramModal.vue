<template>
    <div
        class="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
        @click.self="emit('close')"
    >
        <form
            class="w-full max-w-lg space-y-4 rounded border border-zinc-200 bg-white p-5 shadow-xl"
            role="dialog"
            aria-modal="true"
            aria-labelledby="create-program-title"
            @submit.prevent="submit"
        >
            <div class="flex items-start justify-between gap-4">
                <div>
                    <h2 id="create-program-title" class="text-lg font-semibold">
                        Create new program
                    </h2>
                    <p class="text-xs text-zinc-600">
                        Give the program a name.
                    </p>
                </div>
                <button
                    type="button"
                    class="btn px-2 py-0.5"
                    aria-label="Close"
                    @click="emit('close')"
                >
                    ✕
                </button>
            </div>

            <div class="space-y-1">
                <label class="flex flex-col gap-1 text-xs text-zinc-600">
                    Name
                    <input
                        v-model="name"
                        class="field"
                        autofocus
                        placeholder="program"
                    />
                </label>
                <p v-if="nameError" class="text-xs text-red-600">
                    {{ nameError }}
                </p>
            </div>

            <details class="rounded border border-zinc-200 p-3">
                <summary
                    class="cursor-pointer text-xs font-semibold uppercase tracking-wide text-zinc-600"
                >
                    Advanced options
                </summary>

                <div class="mt-3 space-y-3">
                    <label class="flex flex-col gap-1 text-xs text-zinc-600">
                        Folder
                        <input
                            v-model="folder"
                            class="field"
                            placeholder="optional"
                        />
                    </label>

                    <div class="grid grid-cols-2 gap-3">
                        <label
                            class="flex flex-col gap-1 text-xs text-zinc-600"
                        >
                            Compile on
                            <select v-model="compileOn" class="field">
                                <option value="first_post">first post</option>
                                <option value="rule">rule</option>
                                <option value="compile">compile</option>
                            </select>
                        </label>

                        <label
                            class="flex flex-col gap-1 text-xs text-zinc-600"
                        >
                            Max history
                            <input
                                v-model.number="maxHistory"
                                type="number"
                                min="0"
                                step="1"
                                class="field"
                            />
                        </label>
                    </div>
                    <p v-if="maxHistoryError" class="text-xs text-red-600">
                        {{ maxHistoryError }}
                    </p>

                    <fieldset class="space-y-2">
                        <legend class="mb-1 text-xs text-zinc-600">
                            Options
                        </legend>
                        <label class="flex items-center gap-2 text-sm">
                            <input v-model="useCache" type="checkbox" />
                            Use cache
                        </label>
                        <label class="flex items-center gap-2 text-sm">
                            <input v-model="autoResetRules" type="checkbox" />
                            Auto reset rules
                        </label>
                        <label class="flex items-center gap-2 text-sm">
                            <input
                                v-model="builtinRulesActivation"
                                type="checkbox"
                            />
                            Builtin rules activation
                        </label>
                        <label class="flex items-center gap-2 text-sm">
                            <input
                                v-model="restoreStateOnRecompile"
                                type="checkbox"
                            />
                            Restore state on recompile
                        </label>
                    </fieldset>
                </div>
            </details>

            <div class="flex justify-end gap-2 pt-2">
                <button type="button" class="btn" @click="emit('close')">
                    Cancel
                </button>
                <button type="submit" class="btn" :disabled="!valid">
                    Create
                </button>
            </div>
        </form>
    </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from "vue";

import type { CompileOn, ProgramOptions } from "@/stores/programs";

const props = defineProps<{ existingNames: string[] }>();

const emit = defineEmits<{
    close: [];
    create: [options: ProgramOptions];
}>();

const name = ref("program");
const folder = ref("");
const useCache = ref(true);
const compileOn = ref<CompileOn>("first_post");
const maxHistory = ref<number | string>(50);
const autoResetRules = ref(true);
const builtinRulesActivation = ref(true);
const restoreStateOnRecompile = ref(true);

const trimmedName = computed(() => name.value.trim());

const nameError = computed(() => {
    if (trimmedName.value === "") {
        return "Name is required.";
    }

    if (props.existingNames.includes(trimmedName.value)) {
        return "A program with this name already exists.";
    }

    return "";
});

const maxHistoryError = computed(() => {
    const value = maxHistory.value;

    if (typeof value !== "number" || !Number.isInteger(value) || value < 0) {
        return "Max history must be a non-negative integer.";
    }

    return "";
});

const valid = computed(
    () => nameError.value === "" && maxHistoryError.value === "",
);

function submit(): void {
    if (!valid.value) {
        return;
    }

    const trimmedFolder = folder.value.trim();

    emit("create", {
        name: trimmedName.value,
        folder: trimmedFolder === "" ? null : trimmedFolder,
        use_cache: useCache.value,
        compile_on: compileOn.value,
        max_history: Number(maxHistory.value),
        auto_reset_rules: autoResetRules.value,
        builtin_rules_activation: builtinRulesActivation.value,
        restore_state_on_recompile: restoreStateOnRecompile.value,
    });
}

function onKeydown(event: KeyboardEvent): void {
    if (event.key === "Escape") {
        emit("close");
    }
}

onMounted(() => document.addEventListener("keydown", onKeydown));
onBeforeUnmount(() => document.removeEventListener("keydown", onKeydown));
</script>
