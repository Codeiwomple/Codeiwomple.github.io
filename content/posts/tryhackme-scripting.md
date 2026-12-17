Title: Try Hack Me – Scripting
Author: wireintheghost
Date: 2020-04-16T17:46:35+01:00
Slug: tryhackme-scripting
Wpdate: 2020/04/16
Source: https://wireintheghost.wordpress.com/2020/04/16/tryhackme-scripting/
Summary: For this post I will be walking through the Scripting room from tryhackme.com. The idea is to use Python to write some basic scripts in order to solve challenges in a CTF format. I have given a brief summary of each task and a quick outline of the steps I followed when writing the scripts, […]
Shareimage: media/2020/04/titlecard-12-1.png
Modified: 2020-04-20T20:37:39+01:00
Status: published
Category: Cybersecurity
Series: Cybersecurity
Series_slug: cybersecurity
Series_order: 1
Series_label: 01
Sketch: script
Series_description: Python scripting puzzles and a look inside AES, from the first diagram to the C++ code.
Series_overview: I first published these posts on wireintheghost. They cover a TryHackMe scripting room in Python and my attempt to implement AES in C++ from the specification.

<div class="original-body">

<figure class="wp-block-image size-large"><a aria-label="View original image, titlecard-12-1.png" class="original-image" href="../../../../media/2020/04/titlecard-12-1.png"><img alt="" decoding="async" height="117" loading="eager" src="../../../../media/2020/04/titlecard-12-1.png" width="497"/></a></figure>
<p class="wp-block-paragraph">For this post I will be walking through the <a href="https://tryhackme.com/room/scripting">Scripting room</a> from tryhackme.com. The idea is to use Python to write some basic scripts in order to solve challenges in a CTF format. I have given a brief summary of each task and a quick outline of the steps I followed when writing the scripts, comments in the code its self will give a more detailed idea of exactly how it works.  </p>
<h3 class="wp-block-heading" id="section-1">Task 1: Base64</h3>
<p class="wp-block-paragraph">The first task was quite straight forward.  We are required to take a file that had been base64 encoded 50 time and reverse the process revealing the original string. Luckily Python has a <a href="https://github.com/python/cpython/blob/3.8/Lib/base64.py">base64 library</a> ready for us to use so the steps we need are: </p>
<ul class="wp-block-list"><li>Read the file into the <code><strong><em>msg</em></strong></code> variable</li><li>Decode 50 times with a basic <code><strong><em>for</em></strong></code> loop</li></ul>
<pre class="sourceCode highlight" data-language="python"><code><span class="kn">import</span><span class="w"> </span><span class="nn">base64</span><span class="w">
</span><span class="w">
</span><span class="c1">#Open file</span><span class="w">
</span><span class="k">with</span> <span class="nb">open</span><span class="p">(</span><span class="s1">'</span><span class="s1">b64.txt</span><span class="s1">'</span><span class="p">)</span> <span class="k">as</span> <span class="n">f</span><span class="p">:</span><span class="w">
</span>    <span class="n">msg</span> <span class="o">=</span> <span class="n">f</span><span class="o">.</span><span class="n">read</span><span class="p">(</span><span class="p">)</span><span class="w">
</span><span class="w">
</span><span class="c1">#Decode 50 times</span><span class="w">
</span><span class="k">for</span> <span class="n">_</span> <span class="ow">in</span> <span class="nb">range</span><span class="p">(</span><span class="mi">50</span><span class="p">)</span><span class="p">:</span><span class="w">
</span>    <span class="n">msg</span> <span class="o">=</span> <span class="n">base64</span><span class="o">.</span><span class="n">b64decode</span><span class="p">(</span><span class="n">msg</span><span class="p">)</span><span class="w">
</span><span class="w">
</span><span class="nb">print</span><span class="p">(</span><span class="sa">f</span><span class="s2">"</span><span class="s2">The flag is: </span><span class="si">{</span><span class="n">msg</span><span class="o">.</span><span class="n">decode</span><span class="p">(</span><span class="s1">'</span><span class="s1">utf8</span><span class="s1">'</span><span class="p">)</span><span class="si">}</span><span class="s2">"</span><span class="p">)</span></code></pre>
<h3 class="wp-block-heading" id="section-2">Task 2: Gotta Catch em All</h3>
<p class="wp-block-paragraph">For this challenge we were required to connect to a webpage on a given port, retrieve some instructions for a mathematical process, perform a calculation and move onto the next port until we reach port 9867. </p>
<ul class="wp-block-list"><li>Attempt to connect to the server until the port is live</li><li>Once connected, request the data: operation, number, next port</li><li>Receive the data and assign it</li><li>Perform the operation</li><li>Move onto next port</li><li>Repeat this until we hit port 9867</li><li>Display answer</li></ul>
<pre class="sourceCode highlight" data-language="python"><code><span class="kn">import</span><span class="w"> </span><span class="nn">socket</span><span class="w">
</span><span class="kn">import</span><span class="w"> </span><span class="nn">time</span><span class="w">
</span><span class="kn">import</span><span class="w"> </span><span class="nn">re</span><span class="w">
</span><span class="kn">import</span><span class="w"> </span><span class="nn">sys</span><span class="w">
</span><span class="w">
</span><span class="k">def</span><span class="w"> </span><span class="nf">Main</span><span class="p">(</span><span class="p">)</span><span class="p">:</span><span class="w">
</span>    <span class="n">serverIP</span> <span class="o">=</span> <span class="n">sys</span><span class="o">.</span><span class="n">argv</span><span class="p">[</span><span class="mi">1</span><span class="p">]</span> <span class="c1">#Get ip from user input</span><span class="w">
</span>    <span class="n">serverPort</span> <span class="o">=</span> <span class="mi">1337</span><span class="w">
</span>    <span class="n">oldNum</span> <span class="o">=</span> <span class="mi">0</span> <span class="c1">#Start at 0 as per instruction</span><span class="w">
</span><span class="w">
</span>    <span class="k">while</span> <span class="n">serverPort</span> <span class="o">!=</span> <span class="mi">9765</span><span class="p">:</span><span class="w">
</span>        <span class="k">try</span><span class="p">:</span> <span class="c1">#try until port 1337 available</span><span class="w">
</span>            <span class="k">if</span> <span class="n">serverPort</span> <span class="o">==</span> <span class="mi">1337</span><span class="p">:</span><span class="w">
</span>                <span class="nb">print</span><span class="p">(</span><span class="sa">f</span><span class="s2">"</span><span class="s2">Connecting to </span><span class="si">{</span><span class="n">serverIP</span><span class="si">}</span><span class="s2"> waiting for port </span><span class="si">{</span><span class="n">serverPort</span><span class="si">}</span><span class="s2"> to become available...</span><span class="s2">"</span><span class="p">)</span><span class="w">
</span><span class="w">
</span>            <span class="c1">#Create socket and connect to server</span><span class="w">
</span>            <span class="n">s</span> <span class="o">=</span> <span class="n">socket</span><span class="o">.</span><span class="n">socket</span><span class="p">(</span><span class="p">)</span><span class="w">
</span>            <span class="n">s</span><span class="o">.</span><span class="n">connect</span><span class="p">(</span><span class="p">(</span><span class="n">serverIP</span><span class="p">,</span><span class="n">serverPort</span><span class="p">)</span><span class="p">)</span><span class="w">
</span><span class="w">
</span>            <span class="c1">#Send get request to server</span><span class="w">
</span>            <span class="n">gRequest</span> <span class="o">=</span> <span class="sa">f</span><span class="s2">"</span><span class="s2">GET / HTTP/1.0</span><span class="se">\r</span><span class="se">\n</span><span class="s2">Host: </span><span class="si">{</span><span class="n">serverIP</span><span class="si">}</span><span class="s2">:</span><span class="si">{</span><span class="n">serverPort</span><span class="si">}</span><span class="se">\r</span><span class="se">\n</span><span class="se">\r</span><span class="se">\n</span><span class="s2">"</span><span class="w">
</span>            <span class="n">s</span><span class="o">.</span><span class="n">send</span><span class="p">(</span><span class="n">gRequest</span><span class="o">.</span><span class="n">encode</span><span class="p">(</span><span class="s1">'</span><span class="s1">utf8</span><span class="s1">'</span><span class="p">)</span><span class="p">)</span><span class="w">
</span><span class="w">
</span>            <span class="c1">#Retrieve data from get request</span><span class="w">
</span>            <span class="k">while</span> <span class="kc">True</span><span class="p">:</span><span class="w">
</span>                <span class="n">response</span> <span class="o">=</span> <span class="n">s</span><span class="o">.</span><span class="n">recv</span><span class="p">(</span><span class="mi">1024</span><span class="p">)</span><span class="w">
</span>                <span class="k">if</span> <span class="p">(</span><span class="nb">len</span><span class="p">(</span><span class="n">response</span><span class="p">)</span> <span class="o">&lt;</span> <span class="mi">1</span><span class="p">)</span><span class="p">:</span><span class="w">
</span>                    <span class="k">break</span><span class="w">
</span>                <span class="n">data</span> <span class="o">=</span> <span class="n">response</span><span class="o">.</span><span class="n">decode</span><span class="p">(</span><span class="s2">"</span><span class="s2">utf8</span><span class="s2">"</span><span class="p">)</span><span class="w">
</span><span class="w">
</span>            <span class="c1">#Format and assign the data into usable variables</span><span class="w">
</span>            <span class="n">op</span><span class="p">,</span> <span class="n">newNum</span><span class="p">,</span> <span class="n">nextPort</span> <span class="o">=</span> <span class="n">assignData</span><span class="p">(</span><span class="n">data</span><span class="p">)</span><span class="w">
</span>            <span class="c1">#Perform given calculations</span><span class="w">
</span>            <span class="n">oldNum</span> <span class="o">=</span> <span class="n">doMath</span><span class="p">(</span><span class="n">op</span><span class="p">,</span> <span class="n">oldNum</span><span class="p">,</span> <span class="n">newNum</span><span class="p">)</span><span class="w">
</span>            <span class="c1">#Display output and move on</span><span class="w">
</span>            <span class="nb">print</span><span class="p">(</span><span class="sa">f</span><span class="s2">"</span><span class="s2">Current number is </span><span class="si">{</span><span class="n">oldNum</span><span class="si">}</span><span class="s2">, moving onto port </span><span class="si">{</span><span class="n">nextPort</span><span class="si">}</span><span class="s2">"</span><span class="p">)</span><span class="w">
</span>            <span class="n">serverPort</span> <span class="o">=</span> <span class="n">nextPort</span><span class="w">
</span><span class="w">
</span>            <span class="n">s</span><span class="o">.</span><span class="n">close</span><span class="p">(</span><span class="p">)</span><span class="w">
</span><span class="w">
</span>        <span class="k">except</span><span class="p">:</span><span class="w">
</span>            <span class="n">s</span><span class="o">.</span><span class="n">close</span><span class="p">(</span><span class="p">)</span><span class="w">
</span>            <span class="n">time</span><span class="o">.</span><span class="n">sleep</span><span class="p">(</span><span class="mi">3</span><span class="p">)</span> <span class="c1">#Ports update every 4 sec</span><span class="w">
</span>            <span class="k">pass</span><span class="w">
</span><span class="w">
</span>    <span class="nb">print</span><span class="p">(</span><span class="sa">f</span><span class="s2">"</span><span class="s2">The final answer is </span><span class="si">{</span><span class="nb">round</span><span class="p">(</span><span class="n">oldNum</span><span class="p">,</span><span class="mi">2</span><span class="p">)</span><span class="si">}</span><span class="s2">"</span><span class="p">)</span><span class="w">
</span><span class="w">
</span><span class="k">def</span><span class="w"> </span><span class="nf">doMath</span><span class="p">(</span><span class="n">op</span><span class="p">,</span> <span class="n">oldNum</span><span class="p">,</span> <span class="n">newNum</span><span class="p">)</span><span class="p">:</span><span class="w">
</span>    <span class="k">if</span> <span class="n">op</span> <span class="o">==</span> <span class="s1">'</span><span class="s1">add</span><span class="s1">'</span><span class="p">:</span><span class="w">
</span>        <span class="k">return</span> <span class="n">oldNum</span> <span class="o">+</span> <span class="n">newNum</span><span class="w">
</span>    <span class="k">elif</span> <span class="n">op</span> <span class="o">==</span> <span class="s1">'</span><span class="s1">minus</span><span class="s1">'</span><span class="p">:</span><span class="w">
</span>        <span class="k">return</span> <span class="n">oldNum</span> <span class="o">-</span> <span class="n">newNum</span><span class="w">
</span>    <span class="k">elif</span> <span class="n">op</span> <span class="o">==</span> <span class="s1">'</span><span class="s1">divide</span><span class="s1">'</span><span class="p">:</span><span class="w">
</span>        <span class="k">return</span> <span class="n">oldNum</span> <span class="o">/</span> <span class="n">newNum</span><span class="w">
</span>    <span class="k">elif</span> <span class="n">op</span> <span class="o">==</span> <span class="s1">'</span><span class="s1">multiply</span><span class="s1">'</span><span class="p">:</span><span class="w">
</span>        <span class="k">return</span> <span class="n">oldNum</span> <span class="o">*</span> <span class="n">newNum</span><span class="w">
</span>    <span class="k">else</span><span class="p">:</span><span class="w">
</span>        <span class="k">return</span> <span class="kc">None</span><span class="w">
</span><span class="w">
</span><span class="k">def</span><span class="w"> </span><span class="nf">assignData</span><span class="p">(</span><span class="n">data</span><span class="p">)</span><span class="p">:</span><span class="w">
</span>    <span class="n">dataArr</span> <span class="o">=</span> <span class="n">re</span><span class="o">.</span><span class="n">split</span><span class="p">(</span><span class="s1">'</span><span class="s1"> |</span><span class="s1">\</span><span class="s1">*|</span><span class="se">\n</span><span class="s1">'</span><span class="p">,</span> <span class="n">data</span><span class="p">)</span> <span class="c1">#Split data with multi delim</span><span class="w">
</span>    <span class="n">dataArr</span> <span class="o">=</span> <span class="nb">list</span><span class="p">(</span><span class="nb">filter</span><span class="p">(</span><span class="kc">None</span><span class="p">,</span> <span class="n">dataArr</span><span class="p">)</span><span class="p">)</span> <span class="c1">#Filter null strings</span><span class="w">
</span>    <span class="c1">#Assign the last 3 values of the data</span><span class="w">
</span>    <span class="n">op</span> <span class="o">=</span> <span class="n">dataArr</span><span class="p">[</span><span class="o">-</span><span class="mi">3</span><span class="p">]</span><span class="w">
</span>    <span class="n">newNum</span> <span class="o">=</span> <span class="nb">float</span><span class="p">(</span><span class="n">dataArr</span><span class="p">[</span><span class="o">-</span><span class="mi">2</span><span class="p">]</span><span class="p">)</span><span class="w">
</span>    <span class="n">nextPort</span> <span class="o">=</span> <span class="nb">int</span><span class="p">(</span><span class="n">dataArr</span><span class="p">[</span><span class="o">-</span><span class="mi">1</span><span class="p">]</span><span class="p">)</span><span class="w">
</span><span class="w">
</span>    <span class="k">return</span> <span class="n">op</span><span class="p">,</span> <span class="n">newNum</span><span class="p">,</span> <span class="n">nextPort</span><span class="w">
</span><span class="w">
</span><span class="k">if</span> <span class="vm">__name__</span> <span class="o">==</span> <span class="s1">'</span><span class="s1">__main__</span><span class="s1">'</span><span class="p">:</span><span class="w">
</span>    <span class="n">Main</span><span class="p">(</span><span class="p">)</span></code></pre>
<div class="wp-block-syntaxhighlighter-code"><pre class="sourceCode highlight" data-language="python"><code><span class="w">
</span><span class="w">
</span></code></pre></div>
<p class="wp-block-paragraph">Run with:</p>
<pre class="terminal-output console" data-language="console"><code> $python3 webClient.py &lt;ip&gt;</code></pre>
<h2 class="wp-block-heading" id="section-3">Task 3: Encrypted Server Chit Chat</h2>
<p class="wp-block-paragraph">For the last challenge we had to send a request to a web server via UDP and were sent instructions on how to complete the task. We were sent an IV and a key that were to be used to decrypt  an AES CGM cipher text. We were also given a hash for the correct answer and had to keep requesting ‘flags’ until we found the on that matched the given checksum. </p>
<ul class="wp-block-list"><li>Connect to server via UDP to get the initial instructions</li><li>Connect again to receive the next set</li><li>Store key and iv (Hard coded for ease)</li><li>Convert the checksum into a more usable/ readable format</li><li>Connect agin, and receive AES CGM cipher text and tags</li><li>Decrypt</li><li>Hash the plain text and compare it to the given checksum</li><li>Repeat this until a match is found</li></ul>
<pre class="sourceCode highlight" data-language="python"><code><span class="kn">import</span><span class="w"> </span><span class="nn">socket</span><span class="w">
</span><span class="kn">import</span><span class="w"> </span><span class="nn">hashlib</span><span class="w">
</span><span class="kn">import</span><span class="w"> </span><span class="nn">sys</span><span class="w">
</span><span class="kn">from</span><span class="w"> </span><span class="nn">cryptography</span><span class="nn">.</span><span class="nn">hazmat</span><span class="nn">.</span><span class="nn">backends</span><span class="w"> </span><span class="kn">import</span> <span class="n">default_backend</span><span class="w">
</span><span class="kn">from</span><span class="w"> </span><span class="nn">cryptography</span><span class="nn">.</span><span class="nn">hazmat</span><span class="nn">.</span><span class="nn">primitives</span><span class="nn">.</span><span class="nn">ciphers</span><span class="w"> </span><span class="kn">import</span> <span class="p">(</span><span class="w">
</span>    <span class="n">Cipher</span><span class="p">,</span> <span class="n">algorithms</span><span class="p">,</span> <span class="n">modes</span><span class="w">
</span><span class="p">)</span><span class="w">
</span><span class="w">
</span><span class="k">def</span><span class="w"> </span><span class="nf">Main</span><span class="p">(</span><span class="p">)</span><span class="p">:</span><span class="w">
</span>    <span class="n">host</span> <span class="o">=</span> <span class="n">sys</span><span class="o">.</span><span class="n">argv</span><span class="p">[</span><span class="mi">1</span><span class="p">]</span> <span class="c1">#Get ip from user input</span><span class="w">
</span>    <span class="n">port</span> <span class="o">=</span> <span class="mi">4000</span><span class="w">
</span>    <span class="n">server</span> <span class="o">=</span> <span class="p">(</span><span class="n">host</span><span class="p">,</span> <span class="n">port</span><span class="p">)</span><span class="w">
</span>    <span class="n">iv</span> <span class="o">=</span> <span class="sa">b</span><span class="s1">'</span><span class="s1">secureivl337</span><span class="s1">'</span> <span class="c1">#Hardcoded for ease</span><span class="w">
</span>    <span class="n">key</span> <span class="o">=</span> <span class="sa">b</span><span class="s1">'</span><span class="s1">thisisaverysecretkeyl337</span><span class="s1">'</span><span class="w">
</span><span class="w">
</span>    <span class="c1">#Create socket *No need to connect as using UDP</span><span class="w">
</span>    <span class="n">s</span> <span class="o">=</span> <span class="n">socket</span><span class="o">.</span><span class="n">socket</span><span class="p">(</span><span class="n">socket</span><span class="o">.</span><span class="n">AF_INET</span><span class="p">,</span> <span class="n">socket</span><span class="o">.</span><span class="n">SOCK_DGRAM</span><span class="p">)</span><span class="w">
</span><span class="w">
</span>    <span class="c1">#Get initial message</span><span class="w">
</span>    <span class="n">s</span><span class="o">.</span><span class="n">sendto</span><span class="p">(</span><span class="sa">b</span><span class="s2">"</span><span class="s2">hello</span><span class="s2">"</span><span class="p">,</span> <span class="n">server</span><span class="p">)</span><span class="w">
</span>    <span class="nb">print</span><span class="p">(</span><span class="n">recv</span><span class="p">(</span><span class="n">s</span><span class="p">)</span><span class="p">)</span><span class="w">
</span>    <span class="c1">#Get the rest of the information</span><span class="w">
</span>    <span class="n">s</span><span class="o">.</span><span class="n">sendto</span><span class="p">(</span><span class="sa">b</span><span class="s2">"</span><span class="s2">ready</span><span class="s2">"</span><span class="p">,</span> <span class="n">server</span><span class="p">)</span><span class="w">
</span>    <span class="n">data</span> <span class="o">=</span> <span class="n">recv</span><span class="p">(</span><span class="n">s</span><span class="p">)</span><span class="w">
</span>    <span class="nb">print</span><span class="p">(</span><span class="n">data</span><span class="p">)</span><span class="w">
</span>    <span class="n">checksum</span> <span class="o">=</span> <span class="n">data</span><span class="p">[</span><span class="mi">104</span><span class="p">:</span><span class="mi">136</span><span class="p">]</span><span class="o">.</span><span class="n">hex</span><span class="p">(</span><span class="p">)</span> <span class="c1">#Convert to hex to make comparison easier</span><span class="w">
</span><span class="w">
</span>    <span class="c1">#Loop flags until checksums match</span><span class="w">
</span>    <span class="k">while</span> <span class="kc">True</span><span class="p">:</span><span class="w">
</span>        <span class="c1">#Get the cipher text</span><span class="w">
</span>        <span class="n">s</span><span class="o">.</span><span class="n">sendto</span><span class="p">(</span><span class="sa">b</span><span class="s2">"</span><span class="s2">final</span><span class="s2">"</span><span class="p">,</span> <span class="n">server</span><span class="p">)</span><span class="w">
</span>        <span class="n">cText</span> <span class="o">=</span> <span class="nb">bytes</span><span class="p">(</span><span class="n">recv</span><span class="p">(</span><span class="n">s</span><span class="p">)</span><span class="p">)</span><span class="w">
</span>        <span class="c1">#Get the tag</span><span class="w">
</span>        <span class="n">s</span><span class="o">.</span><span class="n">sendto</span><span class="p">(</span><span class="sa">b</span><span class="s2">"</span><span class="s2">final</span><span class="s2">"</span><span class="p">,</span> <span class="n">server</span><span class="p">)</span><span class="w">
</span>        <span class="n">tag</span> <span class="o">=</span> <span class="nb">bytes</span><span class="p">(</span><span class="n">recv</span><span class="p">(</span><span class="n">s</span><span class="p">)</span><span class="p">)</span><span class="w">
</span>        <span class="c1">#Decrypt</span><span class="w">
</span>        <span class="n">pText</span> <span class="o">=</span> <span class="n">decrypt</span><span class="p">(</span><span class="n">key</span><span class="p">,</span> <span class="n">iv</span><span class="p">,</span> <span class="n">cText</span><span class="p">,</span> <span class="n">tag</span><span class="p">)</span><span class="w">
</span>        <span class="c1">#Compare</span><span class="w">
</span>        <span class="k">if</span> <span class="n">hashlib</span><span class="o">.</span><span class="n">sha256</span><span class="p">(</span><span class="n">pText</span><span class="p">)</span><span class="o">.</span><span class="n">hexdigest</span><span class="p">(</span><span class="p">)</span> <span class="o">!=</span> <span class="n">checksum</span><span class="p">:</span><span class="w">
</span>            <span class="k">continue</span><span class="w">
</span>        <span class="k">else</span><span class="p">:</span><span class="w">
</span>            <span class="nb">print</span><span class="p">(</span><span class="sa">f</span><span class="s2">"</span><span class="s2">The flag is: </span><span class="si">{</span><span class="n">pText</span><span class="si">}</span><span class="s2">"</span><span class="p">)</span><span class="w">
</span>            <span class="k">break</span><span class="w">
</span><span class="w">
</span><span class="k">def</span><span class="w"> </span><span class="nf">recv</span><span class="p">(</span><span class="n">s</span><span class="p">)</span><span class="p">:</span><span class="w">
</span>    <span class="k">try</span><span class="p">:</span><span class="w">
</span>        <span class="n">data</span> <span class="o">=</span> <span class="n">s</span><span class="o">.</span><span class="n">recv</span><span class="p">(</span><span class="mi">1024</span><span class="p">)</span><span class="w">
</span>        <span class="k">return</span> <span class="n">data</span><span class="w">
</span>    <span class="k">except</span> <span class="ne">Exception</span> <span class="k">as</span> <span class="n">e</span><span class="p">:</span><span class="w">
</span>        <span class="nb">print</span><span class="p">(</span><span class="nb">str</span><span class="p">(</span><span class="n">e</span><span class="p">)</span><span class="p">)</span><span class="w">
</span><span class="w">
</span><span class="k">def</span><span class="w"> </span><span class="nf">decrypt</span><span class="p">(</span><span class="n">key</span><span class="p">,</span> <span class="n">iv</span><span class="p">,</span> <span class="n">cText</span><span class="p">,</span> <span class="n">tag</span><span class="p">)</span><span class="p">:</span><span class="w">
</span>    <span class="c1">#Create AES GCM decryptor object</span><span class="w">
</span>    <span class="n">decryptor</span> <span class="o">=</span> <span class="n">Cipher</span><span class="p">(</span><span class="n">algorithms</span><span class="o">.</span><span class="n">AES</span><span class="p">(</span><span class="n">key</span><span class="p">)</span><span class="p">,</span> <span class="n">modes</span><span class="o">.</span><span class="n">GCM</span><span class="p">(</span><span class="n">iv</span><span class="p">,</span> <span class="n">tag</span><span class="p">)</span><span class="p">,</span><span class="w">
</span>    <span class="n">backend</span> <span class="o">=</span> <span class="n">default_backend</span><span class="p">(</span><span class="p">)</span><span class="p">)</span><span class="o">.</span><span class="n">decryptor</span><span class="p">(</span><span class="p">)</span><span class="w">
</span>    <span class="c1">#Return decrypted text</span><span class="w">
</span>    <span class="k">return</span> <span class="n">decryptor</span><span class="o">.</span><span class="n">update</span><span class="p">(</span><span class="n">cText</span><span class="p">)</span> <span class="o">+</span> <span class="n">decryptor</span><span class="o">.</span><span class="n">finalize</span><span class="p">(</span><span class="p">)</span><span class="w">
</span><span class="w">
</span><span class="k">if</span> <span class="vm">__name__</span> <span class="o">==</span> <span class="s1">'</span><span class="s1">__main__</span><span class="s1">'</span><span class="p">:</span><span class="w">
</span>    <span class="n">Main</span><span class="p">(</span><span class="p">)</span></code></pre>
<p class="wp-block-paragraph"></p>

</div>
