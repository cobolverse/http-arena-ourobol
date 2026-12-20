-- wrk script: a mix like the hackathon's (a quarter 4xx), both content types, a
-- coffee URI, and Accept-Additions with q weights. wrk's request check knows no
-- BREW and no percent-encoded scheme, so it sends POST, which the RFC answers alike.
local reqs = {
  {"POST", "/pot-3", "message/coffeepot", "Skim;q=0.5, Whisky, Vanilla;q=0.8", "start"},
  {"POST", "/pot-0", "message/coffeepot", nil, "start"},
  {"POST", "/pot-7", "application/coffee-pot-command", "Rum;q=0.5, Cream;q=0.5", "start"},
  {"POST", "/pot-1", "message/coffeepot", "Sugar;q=0.9, Cream", "start"},
  {"POST", "koffie://localhost:8080/pot-4", "message/coffeepot", nil, "start"},
  {"POST", "/pot-2", "message/coffeepot", "Vanilla;q=0.4, Rum", "start"},
  {"POST", "/pot-5", "message/coffeepot", "Cream", "stop"},
  {"POST", "/pot-9", "message/coffeepot", "Almond ; q=0.25 , Half-and-half,Chocolate;q=0.75", "start"},
}
local built = {}
for i, r in ipairs(reqs) do
  local h = { ["Host"] = "localhost:8080", ["Content-Type"] = r[3] }
  if r[4] then h["Accept-Additions"] = r[4] end
  built[i] = wrk.format(r[1], r[2], h, r[5])
end
local n = 0
request = function()
  n = n % #built + 1
  return built[n]
end
