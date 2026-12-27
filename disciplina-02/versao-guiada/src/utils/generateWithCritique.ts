import { withRetry } from "./withRetry.ts";
import { openai } from "../clients/openai.ts";


export async function generateWithCritique(
    system: string,
    prompt: string,
): Promise<string>{
    const  draft = await withRetry(async () => {
        const response = await openai.chat.completions.create({
            model: "gpt-4o-mini",
            messages: [
                {
                    role: "system",
                    content: system,
                },
                {
                    role: "user",
                    content: prompt,
                },
            ],
        });
        return response.choices[0]?.message?.content ?? "";
    })

    const  critique = await withRetry(async () => {
        const response = await openai.chat.completions.create({
            model: "gpt-4o-mini",
            messages: [
                {
                    role: "system",
                    content: `Identifique em 1 frase pontos de melhoria na resposta. Se estiver boa diga "aprovado", se não diga o que pode/deve ser melhorado.`,
                },
                {
                    role: "user",
                    content: draft,
                },
            ],
        });
        return response.choices[0]?.message?.content ?? "";
    })

    if ( critique.toLowerCase() === "aprovado" ) {
        return draft;
    } 


    return await withRetry(async () => {
        const response = await openai.chat.completions.create({
            model: "gpt-4o-mini",
            messages: [
                {
                    role: "system",
                    content: `Reescreva a resposta anterior considerando a crítica recebida. Se a crítica for "aprovado", apenas reescreva a resposta de forma mais clara e concisa.`,
                },
                {
                    role: "user",
                    content: `Resposta: ${draft}\n\n Crítica: ${critique}`,
                },
            ],
        });
        return response.choices[0]?.message?.content ?? "";
    })
}