//  const tvShows =() =>{
 //fetch(`https://www.episodate.com/api/most-popular?page=${1}`) //makes the request
// .then((res)=>{
//     return res.json() //capture the response
// }).then((data)=>{
//     console.log(data.tv_shows) //get the response

// for (let show of data.tv_shows){
//     console.log(show.name)
// }

// })
//  }

//  tvShows(1)
//  tvShows(2)
//  tvShows(3)



axios.get(`https://www.episodate.com/api/most-popular?page=${1}`) 
.then(res=>{
    console.log(res.data.tv_shows);
})
.catch(e=>{
    console.log("error", e)
})

const showsContainer =document.querySelector(".container")
const bodyEl =document.body
const nextBtn = document.getElementById("nextBtn")
const previousBtn = document.getElementById("Btn")
const search = document.getElementsByClassName("search")[0]

async function basicShowInfo(pageNum) {
    showsContainer.innerHTML = " "
    const res = await axios.get(`https://www.episodate.com/api/most-popular?page=${pageNum}`) 

    const shows=res.data.tv_shows

    for(let show of shows){
        const showCard= document.createElement("DIV")

        const showImg= document.createElement("IMG")

        const h3= document.createElement("h3")
        const h4= document.createElement("h4")
        const h5= document.createElement("h5")
        const h6= document.createElement("h6")

        h3.textContent =show.name
        h4.textContent =show.id
        h5.textContent = show.start_date
        h6.textContent = show.network
        showImg.src = show.image_thumbnail_path
        showCard.append(showImg)
        showCard.append(h3)
        showCard.append(h4)
        showCard.append(h5)
        showCard.append(h6)
        


        showsContainer.append(showCard)
       // console.log(show.name)
    }
}
//basicShowInfo(2)

let numPage =1
basicShowInfo(numPage)

nextBtn.addEventListener("click",()=>{
    numPage += 1
console.log(numPage)
basicShowInfo(numPage)

})

previousBtn.addEventListener("click", ()=>{
    numPage -= 1
    console.log(numPage)
    basicShowInfo(numPage)
})

search.addEventListener("click", ()=>{
    const searchTerm= document.querySelector(".seach-input").value;
    const shows = document.querySelectorAll(".show-data")

    let matchFound= false;

    shows.forEach(show=>{
        const showName= show.querySelector('h3').textContent.toLowerCase();

        if (showName.includes(searchTerm.toLowerCase())){
            show.computedStyleMap.display='block';
            macthFound= true;
        }else{
            show.computedStyleMap.display='none';
        }
    });

    
})