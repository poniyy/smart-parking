function loadData(){

fetch("/get_data")

.then(res=>res.json())

.then(data=>{

let parking=

document.getElementById("parking");

let logs=

document.getElementById("logs");

parking.innerHTML="";

logs.innerHTML="";

data.slots.forEach(slot=>{

let card=

document.createElement("div");

card.className=

"slot "+slot.status.toLowerCase();

card.innerHTML=

`

<h3>Slot ${slot.id}</h3>

<p>${slot.status}</p>

<button

onclick="toggleSlot(${slot.id},

'${slot.status}')">

${slot.status==="Available"

?

"Book"

:

"Release"}

</button>

`;

parking.appendChild(card);

});

data.logs.forEach(log=>{

logs.innerHTML +=

`${log.time} - ${log.message}<br>`;

});

});

}

function toggleSlot(id,status){

if(status==="Available"){

fetch(`/reserve/${id}`)

.then(()=>loadData());

}

else{

fetch(`/release/${id}`)

.then(()=>loadData());

}

}

loadData();

setInterval(loadData,3000);