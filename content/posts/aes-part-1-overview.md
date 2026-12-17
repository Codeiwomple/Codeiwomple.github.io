Title: AES – Part 1 : Overview
Author: wireintheghost
Date: 2020-06-24T13:20:24+01:00
Slug: aes-part-1-overview
Wpdate: 2020/06/24
Source: https://wireintheghost.wordpress.com/2020/06/24/aes-part-1-overview/
Summary: This is going to be the first of 3 posts on AES encryption. Here I will just give a brief overview of how AES works and explain what some of the terminology means. Post 2 will give a more detailed explanation of what exactly is happening and how its done, and in post 3 we […]
Shareimage: media/2020/06/banner.jpg
Status: published
Category: Cybersecurity
Series: Cybersecurity
Series_slug: cybersecurity
Series_order: 2
Series_label: 02
Sketch: matrix

<div class="original-body">

<figure class="wp-block-image size-large"><a aria-label="View original image, banner.jpg" class="original-image" href="../../../../media/2020/06/banner.jpg"><img alt="" decoding="async" height="950" loading="eager" src="../../../../media/2020/06/banner.jpg" width="1800"/></a></figure>
<p class="wp-block-paragraph">This is going to be the first of 3 posts on AES encryption. Here I will just give a brief overview of how AES works and explain what some of the terminology means. Post 2 will give a more detailed explanation of what exactly is happening and how its done, and in post 3 we will go through a python implementation of AES using its built in libraries.  </p>
<p class="wp-block-paragraph">So first of all I am just going to explain a few key terms that will be used throughout theses posts:</p>
<ul class="wp-block-list"><li><strong>Cipher:</strong> This is the method or algorithm used to encrypt data.</li><li><strong>Algorithm:</strong> A set of instructions that can be followed in order to solve a problem or task.</li><li><strong>Block Cipher:</strong> An algorithm that encrypts one chunk of data at a time, as opposed to stream ciphers that work one bit at a time. </li><li><strong>Symmetric encryption:</strong> Uses the same key for both encryption and decryption. AES is an example of Symmetric encryption.</li><li><strong>Asymmetric encryption:</strong> Uses different keys for encryption and decryption. RSA is an example of asymmetric encryption.</li></ul>
<p class="wp-block-paragraph">AES stands for Advanced Encryption Standard and is a block encryption method that uses an algorithm called the Rijndael Cipher. The Rijndael algorithm was invented by 2 Belgian cryptographers: Vincent Rijmen and Joan Daemen. It uses 128 bit blocks and can support keys of 128, 192 and 256 bits. For these posts we will concentrate on the 128 bit variation. </p>
<p class="wp-block-paragraph">It works by taking the plain text and a key, putting them into matrix form and performing a number of transformations to produce the cipher text. Below is a quick description of the process, post 2 gives a description of what is actually happening at each stage. </p>
<p class="wp-block-paragraph"><strong>The encryption process: </strong></p>
<p class="wp-block-paragraph">The transformations are categorized into 11 rounds. There is an initial round, 9 main rounds and a final round. </p>
<figure class="wp-block-image size-large"><a aria-label="View original image, screenshot_2020-06-24-aes-rijndael-cipher-explained-as-a-flash-animation.png" class="original-image" href="../../../../media/2020/06/screenshot_2020-06-24-aes-rijndael-cipher-explained-as-a-flash-animation.png"><img alt="" decoding="async" height="512" loading="lazy" src="../../../../media/2020/06/screenshot_2020-06-24-aes-rijndael-cipher-explained-as-a-flash-animation.png" width="680"/></a></figure>
<p class="wp-block-paragraph">As you can see from the above <a href="https://www.youtube.com/watch?v=gP4PqVGudtg">diagram</a> the initial round consists of one transformation where a part of the key is added to the ‘state’. (State refers to the current state of the data/ plain text going through the transformation). </p>
<p class="wp-block-paragraph">The 9 main rounds are broken down into 4 transformations.</p>
<ul class="wp-block-list"><li>Substitute bytes: Simply 1 for 1 of the bytes in the current ‘state’ with ones from a look up table.</li><li>Shift rows: Each row is rotated left by its row number i.e. the top row: row 0, is not moved. the second row: row 1, is shifted by 1 etc</li><li>Mix columns: This transformation is a matrix multiplication by a defined 4×4 matrix. Each column is transformed 1 at a time. </li></ul>
<p class="wp-block-paragraph">And the final round does not have a mix columns transformation. </p>
<p class="wp-block-paragraph"><strong>The key expansion process: </strong></p>
<p class="wp-block-paragraph">AES keys can be 128, 192 or 256 bits. A different key is required for each round of the cipher. This is where key expansion comes in. It may be helpful to note that a column of 4 bytes is refereed to as a word. </p>
<p class="wp-block-paragraph">Key expansion, like the encryption process uses several different transformations:</p>
<ul class="wp-block-list"><li>Rotate word: This function simply takes a column of 4 bytes and rotates them up by one position.</li><li>Substitute word: Simple 1 for 1 substitution from a look up table. </li><li>Rcon: This one require some maths. For the purposes of this post a byte is transformed into a polynomial and used to create another matrix. </li></ul>
<p class="wp-block-paragraph">The results of the 3 transformations are then ‘XOR’ together to give the key for a round. This is repeated to make the required number of keys. </p>

</div>
