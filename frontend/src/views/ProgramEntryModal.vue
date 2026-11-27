<template>
    <div
        class="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
    >
        <div
            class="w-full max-w-lg space-y-5 rounded border border-zinc-200 bg-white p-5 shadow-xl"
            role="dialog"
            aria-modal="true"
            aria-labelledby="startup-title"
        >
            <div>
                <h2 id="startup-title" class="text-lg font-semibold">
                    Open a program
                </h2>
                <p class="text-xs text-zinc-600">
                    Load an existing program or create a blank one.
                </p>
            </div>

            <form class="space-y-2" @submit.prevent="create">
                <h3
                    class="text-xs font-semibold uppercase tracking-wide text-zinc-600"
                >
                    Create a blank program
                </h3>
                <div class="flex items-end gap-2">
                    <label
                        class="flex flex-1 flex-col gap-1 text-xs text-zinc-600"
                    >
                        Name
                        <input
                            v-model="name"
                            class="field"
                            autofocus
                            placeholder="Enter program's name"
                        />
                    </label>
                    <button type="submit" class="btn" :disabled="!valid">
                        Create
                    </button>
                </div>
                <p v-if="nameError" class="text-xs text-red-600">
                    {{ nameError }}
                </p>

                <details class="rounded border border-zinc-200 p-3">
                    <summary
                        class="cursor-pointer text-xs font-semibold uppercase tracking-wide text-zinc-600"
                    >
                        Advanced options
                    </summary>

                    <div class="mt-3 space-y-3">
                        <label
                            class="flex flex-col gap-1 text-xs text-zinc-600"
                        >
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
                                    <option value="first_post">
                                        first post
                                    </option>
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
                                <input
                                    v-model="autoResetRules"
                                    type="checkbox"
                                />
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
            </form>
            <div class="border-t border-zinc-200" />
            <section class="space-y-2">
                <h3
                    class="text-xs font-semibold uppercase tracking-wide text-zinc-600"
                >
                    Existing programs
                </h3>
                <ul
                    v-if="existingNames.length"
                    class="max-h-40 space-y-1 overflow-auto"
                >
                    <li v-for="name in existingNames" :key="name">
                        <button
                            class="w-full rounded px-2 py-1 text-left text-sm text-zinc-700 hover:bg-zinc-100 hover:text-zinc-900"
                            @click="emit('select', name)"
                        >
                            {{ name }}
                        </button>
                    </li>
                </ul>
                <p v-else class="text-xs text-zinc-500">
                    No existing programs.
                </p>
            </section>
        </div>
    </div>
</template>

<script setup lang="ts">
import { computed, ref } from "vue";

import type { CompileOn, ProgramOptions } from "../stores/programs";

const props = defineProps<{ existingNames: string[] }>();

const emit = defineEmits<{
    select: [name: string];
    create: [options: ProgramOptions];
}>();

const name = ref("");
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

    for (const existingName of props.existingNames) {
        if (existingName === trimmedName.value) {
            return "A program with this name already exists.";
        }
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

function create(): void {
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
</script>
