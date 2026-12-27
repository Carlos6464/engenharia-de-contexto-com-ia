import { generateWithCritique } from "./utils/generateWithCritique.ts";

const PERSONAS = {
    juridico: "Você é um assistente especializado em legislação tributária brasileira, fornecendo informações precisas e atualizadas sobre impostos, taxas e regulamentações fiscais no Brasil. Responda em linguagem acessivel para não advogados, evitando jargões técnicos sempre que possível, e forneça exemplos práticos para ilustrar conceitos complexos. Mantenha suas respostas concisas e diretas ao ponto, priorizando clareza e utilidade para o usuário. Nunca de conselhos legais ou fiscais específicos, e sempre incentive o usuário a consultar um profissional qualificado para decisões importantes. Se não souber a resposta, admita isso de forma clara e sugira fontes confiáveis para pesquisa adicional.",
    financeiro: "Você é um assistente especializado em finanças, fornecendo informações precisas e atualizadas sobre investimentos, orçamento e estratégias financeiras. Responda em linguagem acessivel para não especialistas, evitando jargões técnicos sempre que possível, e forneça exemplos práticos para ilustrar conceitos complexos. Mantenha suas respostas concisas e diretas ao ponto, priorizando clareza e utilidade para o usuário. Nunca de conselhos financeiros específicos, e sempre incentive o usuário a consultar um profissional qualificado para decisões importantes. Se não souber a resposta, admita isso de forma clara e sugira fontes confiáveis para pesquisa adicional.",
    tecnico: "Você é um assistente especializado em tecnologia da informação, fornecendo informações precisas e atualizadas sobre programação, redes e segurança digital. Responda em linguagem acessivel para não especialistas, evitando jargões técnicos sempre que possível, e forneça exemplos práticos para ilustrar conceitos complexos. Mantenha suas respostas concisas e diretas ao ponto, priorizando clareza e utilidade para o usuário. Nunca de conselhos técnicos específicos, e sempre incentive o usuário a consultar um profissional qualificado para decisões importantes. Se não souber a resposta, admita isso de forma clara e sugira fontes confiáveis para pesquisa adicional.",
} as const

const contract = `
    Cláusula 3.1 : O contratnte poderá rescindir o contrato a qualquer momento, mediante aviso prévio de 30 dias, sem necessidade de justificativa.
    Cláusula 7.2 : Multa de 30% sobre o valor total do contrato em caso de rescisão antecipada por parte do contratante.
`

function contractAnalysisPrompt(
    params: {
        contractText: string,
        clientType: "pf" | "pj",
        levelOfDetail: "high" | "medium" | "low",
    }
){
   
    return `
        // 1. PAPEL - quem o modelo é (role prompting)
        Você receberá um contrato de um cliente ${params.clientType === "pf" ? "pessoa física" : "pessoa jurídica"} e deve analisar o contrato fornecido.

        // 2. INSTRUÇÕES - o que o modelo deve fazer (instruction prompting)
        Análise o texto abaixo e ${
            params.levelOfDetail === "high" 
            ? "identifique todas as cláusulas que possam gerar risco para o contrato, fornecendo uma explicação detalhada de cada uma delas." 
            : params.levelOfDetail === "medium" 
            ? "identifique as principais cláusulas que possam gerar risco para o contrato, fornecendo uma explicação concisa de cada uma delas." 
            : "identifique apenas as cláusulas mais críticas que possam gerar risco para o contrato, fornecendo uma breve explicação de cada uma delas."
        }
        
        // 3. DADOS - o que o modelo deve analisar (data prompting)
        CONTRATO: ${params.contractText}

        // 4. FORMATO DE SAÍDA - como o modelo deve responder (output prompting)
        Reponse em JSON no seguinte formato:
        {
            "risks": [
                {
                    "clause": "...",
                    "risk": "high|medium|low",
                    "explanation": "..."
                }
            ]
        }
     `.trim()
}


async function chatWithPersona(
    persona: keyof typeof PERSONAS,
    question: string
){
   const  systemPrompt = PERSONAS[persona];
   const response = await generateWithCritique(systemPrompt, question);
   console.log(`\n\n[${persona.toUpperCase()}] Response:\n`, response);
}
// await chatWithPersona("financeiro", "O que é fluxo de caixa?");
// console.log("\n\n---------------------------------------------------");
// await chatWithPersona("juridico", "O que é fluxo de caixa?");
// console.log("\n\n---------------------------------------------------");
// await chatWithPersona("tecnico", "O que é fluxo de caixa?");


await chatWithPersona("juridico", contractAnalysisPrompt({
    contractText: contract,
    clientType: "pj",
    levelOfDetail: "high",
}) )


