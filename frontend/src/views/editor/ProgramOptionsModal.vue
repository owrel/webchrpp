<template>
    <div
        class="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
        @click.self="emit('close')"
    >
        <div
            class="w-full max-w-lg space-y-4 rounded border border-zinc-200 bg-white p-5 shadow-xl"
            role="dialog"
            aria-modal="true"
            aria-labelledby="program-options-title"
        >
            <div class="flex items-start justify-between gap-4">
                <div>
                    <h2 id="program-options-title" class="text-lg font-semibold">
                        Program options
                    </h2>
                    <p class="text-xs text-zinc-600">
                        Actions and parameters for the current program.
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

            <section class="space-y-2">
                <h3
                    class="text-xs font-semibold uppercase tracking-wide text-zinc-600"
                >
                    Actions
                </h3>
                <button
                    type="button"
                    class="btn"
                    :disabled="busy"
                    @click="emit('clear-cache')"
                >
                    Clear cache
                </button>
            </section>
        </div>
    </div>
</template>

<script setup lang="ts">
defineProps<{ busy: boolean }>();

const emit = defineEmits<{
    close: [];
    "clear-cache": [];
}>();
</script>
