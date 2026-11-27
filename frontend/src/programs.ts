import type { ProgramOptions } from "./stores/programs";
import { defaultProgramOptions, useProgramsStore } from "./stores/programs";

type ProgramsStore = ReturnType<typeof useProgramsStore>;

export interface SavedProgram {
    source: string;
    store: string[];
}

export async function listSavedPrograms(): Promise<string[]> {
    const response = await fetch("/api/program/all");

    if (!response.ok) {
        throw new Error(`Could not load programs (${response.status})`);
    }

    return (await response.json()) as string[];
}

export async function loadSavedProgram(
    name: string,
): Promise<SavedProgram | null> {
    const response = await fetch(`/api/program/${encodeURIComponent(name)}`);

    if (response.status === 404) {
        return null;
    }

    if (!response.ok) {
        throw new Error(
            `Could not load program "${name}" (${response.status})`,
        );
    }

    const data = await response.json();

    return {
        source: data.source ?? "",
        store: data.store ?? [],
    };
}

export async function deleteProgram(
    programsStore: ProgramsStore,
    name: string,
): Promise<void> {
    const response = await fetch(`/api/program/${encodeURIComponent(name)}`, {
        method: "DELETE",
    });

    if (!response.ok) {
        throw new Error(
            `Could not delete program "${name}" (${response.status})`,
        );
    }

    programsStore.remove(name);
}

export function openProgram(programsStore: ProgramsStore, name: string): void {
    if (programsStore.exists(name)) {
        programsStore.select(name);
    } else {
        programsStore.create(defaultProgramOptions(name));
    }
}

export function createProgram(
    programsStore: ProgramsStore,
    options: ProgramOptions,
): void {
    programsStore.create(options);
}
