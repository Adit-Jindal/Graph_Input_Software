export function buildAdjacencyFromTextarea(text){
  try{
    return JSON.parse(text)
  }catch(e){
    throw new Error('Invalid JSON adjacency input')
  }
}
