export async function fetchQuestions(){
  const res = await fetch('/api/questions')
  return res.json()
}

export async function submitAnswer(qid, answer, input_type='adjacency'){
  const res = await fetch('/api/submit', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({question_id: qid, answer, input_type})
  })
  return res.json()
}
