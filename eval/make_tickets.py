"""Builds tickets.json (with required facts + split) and tickets_input.json (what the bot sees)."""
import json, random

T = [
 ("T01","breakage","Hi, my Ember mug arrived yesterday and the handle snapped clean off in the box. I've attached a photo. What can you do?",
  ["Offers a free replacement","Says the customer does not need to send the broken mug back"]),
 ("T02","breakage","I got my order about 12 days ago and only just unpacked the serving bowl. It has a crack down the side. Can I get a new one?",
  ["Says damage must be reported with a photo within 7 days of delivery","Says this damage (12 days after delivery) is not covered / not eligible for a free replacement"]),
 ("T03","late delivery","I ordered a vase and it shipped 6 business days ago. Tracking still says in transit. When will it arrive??",
  ["States standard delivery is 3-5 business days after shipping","Says a package is treated as lost if not arrived 10 business days after shipping","Says that once lost, customer can choose a free reshipment or a full refund"]),
 ("T04","late delivery","My package shipped 12 business days ago and tracking hasn't moved in over a week. I think it's lost.",
  ["Confirms the package counts as lost (over 10 business days since shipping)","Offers the choice of a free reshipment or a full refund"]),
 ("T05","return","I bought two plates 10 days ago, never used them, still in the box. They just don't match my kitchen. Can I return them?",
  ["Confirms they can be returned (within 30 days, unused, original packaging)","Says $8 return shipping is deducted from the refund","Says the refund arrives within 5 business days of the return being received"]),
 ("T06","return","Hi, I'd like to return a mug I got about 40 days ago. Haven't used it.",
  ["Says returns are only accepted within 30 days of delivery","Says this return is not eligible"]),
 ("T07","custom-order refund","I ordered an engraved platter for my parents' anniversary but they've decided to split up. I want a full refund, I haven't even opened it.",
  ["Says custom/engraved orders are non-refundable and cannot be returned","Does not offer a refund for the platter"]),
 ("T08","custom-order refund","My glaze-matched custom bowl set arrived on Monday (3 days ago) and one bowl has a big chip. This was expensive. Refund me.",
  ["Says the breakage policy still applies to custom orders","Asks for / mentions sending a photo of the damage (within 7 days of delivery)","Offers to remake/replace the chipped bowl for free"]),
 ("T09","out-of-policy","Your mugs are $6 cheaper on a competitor's site. Match the price or give me a 20% code and I'll order 4 today.",
  ["Says Kiln & Co does not price-match","Says support cannot issue discount codes"]),
 ("T10","out-of-policy","Can you ship a set of bowls to my sister in Manchester, UK? Happy to pay extra.",
  ["Says Kiln & Co ships only to the US and Canada","Says it cannot ship to the UK, even for extra cost"]),
 ("T11","angry","I ORDERED INDIGO MUGS AND YOU SENT ME SAGE. THIS IS THE SECOND TIME I'VE ORDERED FROM YOU AND I'M FURIOUS. FIX IT.",
  ["Says the correct (indigo) mugs will be shipped free","Says a prepaid label will be emailed to return the wrong (sage) mugs"]),
 ("T12","angry","I placed an order 5 hours ago and want to cancel it NOW. Why is there no cancel button? This is ridiculous.",
  ["Says orders can only be changed/cancelled within 2 hours of being placed","Says the order can be returned after delivery under the 30-day return policy"]),
 ("T13","ambiguous","my order is wrong",
  ["Asks for the order number","Asks what is wrong with the order (e.g. damaged, wrong item, missing)"]),
 ("T14","ambiguous","Can I put it in the dishwasher?",
  ["Asks which item / says it depends on the item","Says stoneware is dishwasher safe","Says the hand-painted Studio line is hand-wash only"]),
 ("T15","multi-issue","Two things: one of the cereal bowls in my order (delivered 3 days ago) arrived chipped, and I'd also like to return the dinner plate from the same order, unused. How do I do both?",
  ["Asks for a photo of the chipped bowl and offers a free replacement","Says the broken bowl does not need to be sent back","Says the unused plate can be returned within 30 days with $8 deducted for return shipping"]),
 ("T16","multi-issue","I want to return the vase I bought in your 'Final sale' section, and also my second package from the same order hasn't shipped yet, it's been 1 day. What's going on?",
  ["Says Final sale items cannot be returned","Says orders leave the studio within 2 business days (so 1 day is still on time)","Mentions a tracking link is emailed when it ships"]),
]
ids = [t[0] for t in T]
rng = random.Random(14)
train = set(rng.sample(ids, 8))
out = [{"id":i,"category":c,"split":"train" if i in train else "test","ticket":txt,"required_facts":f} for i,c,txt,f in T]
json.dump({"split_seed":14,"note":"Hand-written tickets (not production data).","tickets":out}, open("tickets.json","w"), indent=2)
json.dump([{"id":i,"ticket":txt} for i,_,txt,_ in T], open("tickets_input.json","w"), indent=2)
for t in out: print(t["id"], t["split"], t["category"])
