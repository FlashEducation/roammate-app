"""What it costs to pay a friend back. Each company's own page, January 1, 2027. Left out because their fee pages refuse automatic reading: PayPal, Revolut. Left out for no clear fee: Monzo, Interac in general, Scotiabank."""
VENMO = 'https://venmo.com/resources/our-fees/'
CASH = 'https://cash.app/legal/us/en-us/tos'
APPLE = 'https://support.apple.com/en-us/120401'
ROWS = [
    ('Venmo', 'US', VENMO, 'Free from your balance, bank or debit card. 3% by credit card', 'Moving it to your bank is free in one to three business days. Right away can cost 1.75%, from $0.25 to $25'),
    ('Cash App', 'US', CASH, 'Free from your balance or debit card. 3% by credit card', 'Moving it out is free in one to three business days. Right away costs 0.5% to 2.5%, and you see the fee first'),
    ('Zelle', 'US', 'https://www.zelle.com/faq/are-there-any-fees-send-money-using-zelle', 'Usually free, but check with your bank', 'You both <a href="https://www.zelle.com/faq/can-i-use-zelle-internationally" rel="noopener">need a US bank account</a>'),
    ('Apple Cash', 'US', APPLE, 'Sent from your balance or a debit card', 'For US residents. Moving it to your bank is free in one to three business days. Right away costs 1.7%, from $0.25 to $25'),
    ('Interac e-Transfer, RBC', 'Canada', 'https://www.rbcroyalbank.com/banking-services/interac-e-transfer.html', 'Free from personal chequing accounts', 'Each bank sets its own price, so check yours'),
    ('Faster Payments, Barclays', 'UK', 'https://www.barclays.co.uk/help/payments/payment-information/chaps-payments/', 'Free', 'An ordinary bank transfer. Don’t pick CHAPS by mistake: by phone it’s £25'),
    ('Instant euro transfer', 'Euro countries', 'https://finance.ec.europa.eu/news/new-eu-rules-make-instant-euro-payments-faster-and-safer-2025-10-10_en', 'No more than your bank’s ordinary transfer', 'That’s an EU rule. It arrives in seconds'),
    ('PayID, CommBank', 'Australia', 'https://www.commbank.com.au/digital-banking/pay-id/send-and-receive-money.html', 'Free in the app and online', '<a href="https://www.westpac.com.au/faq/payid-osko-fees/" rel="noopener">Westpac</a> doesn’t charge for it either'),
    ('Wise', 'Many countries', 'https://wise.com/us/pricing/send-money', 'Free between two Wise accounts in the same currency', 'Changing currency costs a fee, which you see before you send'),
]
TABLE = '''<h2>What it costs to pay a friend back</h2>
<p>Paying someone back is usually free. Two things cost money: sending from a credit card, and wanting it in the bank right away. Put in what you owe to see how much.</p>
<form class="tool" id="payback" aria-label="Pay back fee calculator"><label for="pbamt">How much is being paid back, in US dollars?</label><input id="pbamt" type="number" min="1" max="100000" step="0.01" value="200" inputmode="decimal">
<p id="pbsaid" role="status" style="margin:16px 0 0"></p></form>
<script>
{
const a=document.getElementById('pbamt'),o=document.getElementById('pbsaid'),m=x=>'$'+x.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2}),fee=(x,p)=>Math.min(25,Math.max(.25,x*p/100));
const go=()=>{const x=+a.value;if(!(x>=1)){o.textContent='Put in an amount of $1 or more.';return}const b=document.createElement('strong');b.textContent='By credit card on Venmo or Cash App: '+m(x*.03)+' extra.';o.replaceChildren(b,' From your balance or a debit card: nothing. If your friend then wants it in the bank right away, they can lose up to '+m(fee(x,1.75))+' on Venmo and '+m(fee(x,1.7))+' on Apple Cash. Waiting one to three business days is free.')};
a.oninput=go;document.getElementById('payback').onsubmit=e=>e.preventDefault();go();
}
</script>
<table><thead><tr><th scope="col">Way to pay</th><th scope="col">To send</th><th scope="col">Good to know</th></tr></thead><tbody>''' + ''.join(f'<tr><th scope="row"><a href="{u}" rel="noopener">{n}</a><br><small>{w}</small></th><td>{s}.</td><td>{g}.</td></tr>' for n, w, u, s, g in ROWS) + '''</tbody></table>
<p>From each company’s own page on January 1, 2027. PayPal and Revolut aren’t here because we couldn’t read their fee pages, so look at the fee on screen before you send. Your credit card company may add its own charge too.</p>
<p><strong>Friends from different countries?</strong> Venmo, Cash App, Zelle and Apple Cash are mostly for people in the US. Settle up in person before you fly home, or let the friend who’s owed pay less of the next bill.</p>
'''
