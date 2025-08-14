# template_db.py

INSTALLATION_METHODS = {
    "加装 - 粘贴": "Add on with double-sided tape or/and adhesive.",
    "加装 - 额外锁螺丝": "Bolt on or Screw on.",
    "加装 - 原车孔位锁螺丝": "Bolt on with OEM mounting points.",
    "加装 - 额外锁螺丝 + 打胶加固": "Bolt on or Screw on, secure with additional adhesive.",
    "加装 - 粘贴+原车孔位处锁螺丝": "Add on with OEM mounting points, Secure with additional screws or adhesive.",
    "替换 - 原车孔位处锁螺丝": "Replacement with OEM mounting points.",
    "替换 - 原车孔位处锁螺丝 + 额外螺丝加固卡扣位置": "Replacement with OEM mounting points, fasten clips with screws.",
    "替换 - 原车孔位处锁螺丝 + 额外打胶加固": "Replacement with OEM mounting points, secure with adhesive.",
    "加装 - 原车孔位锁螺丝 + 额外打胶/双面胶固定": "Bolt on with OEM mounting points, secure with additional adhesive.",
    "加装 - 粘贴 （无损安装）": "Add on with double-sided tape or/and adhesive.",
    "加装 - 额外螺丝": "Bolt on or Screw on.",
    "加装 - 原车孔位锁螺丝（无损安装）": "Bolt on with OEM mounting points.",
    "加装 -  额外螺丝+打胶/3M加固": "Bolt on or Screw on, secure with additional adhesive.",
    "加装 - 原车孔位锁螺丝+打胶/3M固定": "Add on with OEM mounting points, Secure with additional screws or adhesive.",
    "原车替换 (无损)": "Replacement with OEM mounting points.",
    "原车替换+卡扣位置螺丝加固": "Replacement with OEM mounting points, fasten clips with screws.",
    "原车替换+ 底部螺丝或打胶加固": "Replacement with OEM mounting points, secure with adhesive."
}

BUMPER_REMOVAL = {
    "是": "For best results, bumper removal recommended.",
    "否": "Bumper removal not needed."
}

MATERIAL_OPTIONS = {
    "碳纤-湿碳": {
        "variant": "Vacuumed Carbon",
        "description": "Real Vacuumed Carbon Fiber with UV Protection Clearcoat"
    },
    "碳纤-湿碳（半碳）": {
        "variant": "Partial Vacuumed Carbon",
        "description": "Partial Vacuumed Carbon Fiber with UV Protection Clearcoat: Combination of FRP and Carbon Fiber, FRP (Fiber Glass) is a composite material comprised of carbon fiber reinforced polymers. FRP Part comes with primed finish ready to be sanded and painted."
    },
    "碳纤-湿碳 （单面碳）机盖产品适用": {
        "variant": "Single-sided Vacuumed Carbon",
        "description": "-Top side: Carbon Fiber with UV Protection Clearcoat\n-Underside: FRP with Matte Black Primed Finish"
    },
    "碳纤-湿碳 （双面碳）机盖产品适用": {
        "variant": "Double-sided Vacuumed Carbon",
        "description": "-Top side: Carbon Fiber with UV Protection Clearcoat\n-Underside: Carbon Fiber with Matte Finish"
    },
    "碳纤-干碳": {
        "variant": "Pre-preg Carbon",
        "description": "Real Pre-preg (Dry) Carbon Fiber with UV Protection Clearcoat."
    },
    "碳纤-干碳（半碳）": {
        "variant": "Partial Pre-preg Carbon",
        "description": "Partial Pre-preg (Dry) Carbon Fiber with UV Protection Clearcoat: Combination of FRP and Carbon Fiber, FRP (Fiber Glass) is a composite material comprised of carbon fiber reinforced polymers. FRP Part comes with primed finish ready to be sanded and painted."
    },
    "碳纤-干碳 （单面碳）机盖产品适用": {
        "variant": "Single-sided Pre-preg Carbon",
        "description": "-Top side: Carbon Fiber with UV Protection Clearcoat\n-Underside: FRP with Matte Black Primed Finish"
    },
    "碳纤-干碳（双面碳）机盖产品适用": {
        "variant": "Double-sided Pre-preg Carbon",
        "description": "-Top side: Carbon Fiber with UV Protection Clearcoat\n-Underside: Carbon Fiber with Matte Finish"
    },
    "FRP": {
        "variant": "FRP or Carbon",
        "description": "FRP (Fiber Glass): a composite material comprised of carbon fiber reinforced polymers. FRP Part comes with primed finish ready to be sanded and painted."
    },
    "full frp": {
        "variant": "FRP or Carbon/Paintable",
        "description": "FRP or Carbon/Paintable - this product is meant to be painted by the end-user. The product may be made of FRP, partial carbon fiber, or carbon fiber. Customer does not get a choice between FRP or Carbon."
    },
    "碳纤 改 FRP": {
        "variant": "FRP or Carbon/Paintable",
        "description": "FRP or Carbon/Paintable - this product is meant to be painted by the end-user. The product may be made of FRP, partial carbon fiber, or carbon fiber. Customer does not get a choice between FRP or Carbon."
    },
    "ABS": {
        "variant": "ABS",
        "description": "ABS (Acrylonitrile Butadiene Styrene), is an opaque thermoplastic. It is an amorphous polymer comprised of three monomers, acrylonitrile, butadiene and styrene."
    },
    "PP Polypropylene": {
        "variant": "PP Polypropylene",
        "description": "Polypropylene (PP), also known as polypropene, is a thermoplastic polymer used in a wide variety of applications. It is produced via chain-growth polymerization from the monomer propylene."
    },
    "碳纤-干碳 (半成品)": {
        "variant": "Unpolished Carbon",
        "description": "Made of carbon fiber. Finished product is exposed carbon fiber. It is designed to be painted over during installation."
    },
    "铝": {
        "variant": "Aluminum",
        "description": "Aluminium or aluminum. It is designed to be painted over during installation."
    },
    "Stainless Steel": {
        "variant": "Stainless Steel",
        "description": ""
    },
    "钛合金": {
        "variant": "Titanium",
        "description": ""
    },
    "卡夫龙": {
        "variant": "Carbon Kevlar Hybrid",
        "description": "Carbon Kevlar Hybrid - a composite material that combines the high-strength properties of carbon fiber with the toughness and impact resistance of Kevlar. This hybrid material is used in applications that require both lightweight and durable performance, such as in aerospace, automotive, and sports equipment. The unique blend of carbon's rigidity and Kevlar's flexibility provides superior protection against wear, tear, and impact while maintaining strength and lightness."
    }
}

PATTERN_OPTIONS = {
    "卡夫龙": {
        "variant": "Carbon Kevlar Hybrid",
        "description": "Carbon Kevlar Hybrid with Color - Carbon Kevlar Hybrid that combines Carbon Fiber and Colored Kevlar. This material combines the strength of carbon fiber and the impact resistance of Kevlar, while adding vibrant, custom colors for aesthetic appeal. The blend of these materials, enhanced by the use of colored fibers or coatings, maintains exceptional durability and lightweight properties while offering a unique visual style. This hybrid material is commonly used in high-performance industries, where both appearance and functionality are key, such as in automotive, aerospace, and sports equipment."
    },
    "V纹": {
        "variant": "Woven 3K (V Shaped Weave)",
        "description": "V Shaped Weave - also known as book match weave. It is a type of fabric where the carbon fibers are interlaced in a distinct V-shaped pattern, providing enhanced strength and flexibility. This unique weaving technique helps distribute forces evenly across the material, making it particularly useful in high-performance applications like automotive and aerospace industries. The V-shape weave also offers improved durability and resistance to deformation, making it an ideal choice for components subjected to dynamic stresses."
    },
    "本田纹": {
        "variant": "Honda Black and Red Weave",
        "description": "Honda Black and Red Weave - carbon fiber weave that features a striking, dual-tone design that combines traditional carbon fiber with vibrant red accents for a unique aesthetic. This high-performance material maintains the strength, lightness, and durability of carbon fiber while adding a distinctive visual appeal, often seen in Honda's sports cars and racing models. The contrast between the red and black weave enhances both the functional and visual elements of the parts, making them stand out while offering superior strength and stiffness."
    },
    "斜纹14K": {
        "variant": "Woven 14K",
        "description": "Woven Carbon Fiber (14k) - consists of 14,000 individual carbon filaments bundled together in a single strand, offering a slightly lighter and more flexible alternative to higher filament counts. It is often used in applications where a balance between strength, weight, and cost is important, such as in the production of sporting goods, automotive parts, and lightweight structures. The 14k weave provides good durability and stiffness while maintaining a lower overall weight compared to heavier carbon fiber options."
    },
    "斜纹16K": {
        "variant": "Woven 16k",
        "description": "Woven Carbon Fiber (16k) - refers to the number of carbon filaments (16,000 fibers) bundled together in a single strand, offering a balance of strength and flexibility. This type of carbon fiber is commonly used in applications requiring high performance and durability, such as in automotive, aerospace, and sporting goods industries. The 16k weave provides a slightly thicker, more rigid structure compared to lower filament counts, making it suitable for parts that need to withstand substantial stress and load."
    },
    "斜纹3K": {
        "variant": "Woven 3k (default option)",
        "description": "Woven Carbon Fiber (Standard 2x2 or 3k) - the most common carbon fiber weave. 2x2 weave woven carbon fiber is the default if listing does not specify the pattern. Woven 3K carbon fiber is a lightweight and high-strength material made from bundles of 3,000 carbon filaments (referred to as \"3K\") that are woven into a fabric pattern, typically in a twill or plain weave. It offers excellent tensile strength, stiffness, and durability while maintaining a sleek, smooth appearance with a distinctive checkerboard pattern."
    },
    "锻造": {
        "variant": "Forged (20% extra charge, made to order)",
        "description": "Forged carbon fiber - a composite material made from randomly arranged, short carbon fiber strands combined with resin and compressed in a mold. Forged carbon fiber offers greater design flexibility compared to 3K woven carbon fiber, as it can be molded into more complex shapes without compromising structural integrity. Its random fiber orientation reduces weak points caused by the directional patterns in 3K weaves, enhancing impact resistance. Additionally, it has a unique aesthetic appeal, with a marbled texture that stands out from the uniform weave of 3K carbon fiber."
    },
    "蜂窝纹": {
        "variant": "Honeycomb (20% extra charge, made to order)",
        "description": "Honeycomb carbon fiber - combines woven 3K carbon fiber layers with a lightweight honeycomb weave, creating a sandwich structure that offers exceptional stiffness-to-weight ratio. This configuration provides excellent rigidity, impact resistance, and thermal insulation, making it ideal for aerospace, automotive, and high-performance sporting applications. The honeycomb weave significantly reduces material weight while maintaining strength, making it a preferred choice for lightweight structural components."
    }
}

# 品牌链接和样式
BRAND_LINKS = {
    "ArmorExtend": {"url": "https://armorextend.com", "title": "Armorextend Home Page"},
    "CMST Tuning": {"url": "https://cmsttuning.com", "title": "CMST Tuning Home Page"},
    "Future Design Carbon": {"url": "https://futuredesigncarbon.com", "title": "Future Design Carbon Home Page"},
    "Karbel Carbon": {"url": "https://karbelcarbon.com", "title": "Karbel Carbon Home Page"},
    "TAKD Carbon": {"url": "https://takdcarbon.com", "title": "TAKD Carbon Home Page"},
    "Robot Craftsman": {"url": "https://robotcraftsman.com", "title": "Robot Craftsman Home Page"},
    "Ventus Veloce": {"url": "https://www.ventusveloce.com", "title": "Ventus Veloce Home Page"},
    "SOOQOO": {"url": "https://sooqoocarbon.com", "title": "SOOQOO Home Page"},
}

BRAND_DESCRIPTIONS = {
    "ArmorExtend": {
        "content": (
            '<h3 style="text-align: left;">About&nbsp;<span style="color: rgb(43, 105, 209);"><a style="color: rgb(43, 105, 209);" title="Armorextend Home Page" href="https://armorextend.com/">ArmorExtend</a></span></h3>\n'
            '<p style="text-align: left;"><br><br><span style="color: rgb(43, 105, 209);"><strong><a style="color: rgb(43, 105, 209);" title="Armorextend Home Page" href="https://armorextend.com/">ArmorExtend</a></strong></span><span> with absolute passion for motorsport. The constant desire to strive for quality, to evolve, and the technical know-how have made us what we are today. At <span style="color: rgb(43, 105, 209);"><strong><a style="color: rgb(43, 105, 209);" title="Armorextend Home Page" href="https://armorextend.com/">ArmorExtend</a></strong></span></span><span>, cars are not just modified, they are enhanced.</span><br><br><strong><a title="Armorextend Home Page" href="https://armorextend.com/"><span style="color: rgb(43, 105, 209);">ArmorExtend</span></a></strong><span>&nbsp;offers 3 product lines, with all our engineering skills and feel for a sporty and dynamic design.</span><br><br><span>&nbsp;"AE Series" - Our signature Carbon Fiber Product Line.</span><br><span>&nbsp;"ART&nbsp;</span><span>Series</span><span>" - TOP Notch Premium "Pre-preg" Carbon Fiber. Designed for the enthusiasts who strives for absolute strength and lightness.</span><br><span>"Plustic&nbsp;</span><span>Series</span><span>"&nbsp;-&nbsp;</span><span>Armorextend\'s entry level non-carbon-fiber product line with AE level refinement and finish</span></p>\n'
            '<p style="text-align: center;"><br></p>\n'
            '<div><br></div>'
        )
    },
    "CMST Tuning": {
        "content": (
            '<h3 style="text-align: left;">About <span style="color: rgb(43, 105, 209);"><a href="https://cmsttuning.com/" title="CMST Tuning Home Page" style="color: rgb(43, 105, 209);">CMST Tuning </a></span></h3>\n'
            '<p style="text-align: left;"><br><br><a href="https://cmsttuning.com/" title="CMST Tuning Home Page"><span style="color: rgb(43, 105, 209);">CMST Tuning</span></a> uses Grade A one-piece carbon fiber sheets with a Fiberglass Reinforced Plastic (FRP) skeleton for strength and durability (except on dry carbon products, since it is not needed). Because <span style="color: rgb(43, 105, 209);"><a title="CMST Home Page" href="https://cmsttuning.com/" style="color: rgb(43, 105, 209);">CMST Tuning</a></span> uses one-piece sheets, so you will not see any broken lines or patterns. Rather, all you will notice is just one big consistent weave pattern. In addition to this, all <span style="color: rgb(43, 105, 209);"><a title="CMST Home Page" href="https://cmsttuning.com/" style="color: rgb(43, 105, 209);">CMST Tuning</a> </span>products use a strong clear coat finish. Clear coats are shiny and durable, and they give you the nice "wet" look as opposed to a duller look from gel coats. Lastly, all of <span style="color: rgb(43, 105, 209);"><a title="CMST Tuning Home Page" href="https://cmsttuning.com/" style="color: rgb(43, 105, 209);">CMST Tuning</a></span>\'s carbon sheets are built into the mold, so they do not break and split like the ones where carbon is only wrapped around the skeleton.</p>\n'
            '<h3 style="text-align: left;"><br>Important Information:</h3>\n'
            '<p style="text-align: left;"><br>-All <a title="CMST Tuning Home Page" href="https://cmsttuning.com/"><span style="color: rgb(43, 105, 209);">CMST Tuning </span></a>products come with a 6-month limited clear coat warranty.<br><a title="CMST Tuning Home Page" href="https://cmsttuning.com/"><span style="color: rgb(43, 105, 209);">CMST Tuning</span></a> Parts, unless stated otherwise, may require re-use of some factory parts for a complete installation (for example, trunk lids, hoods for some applications will require re-using the factory license plate garnish)<br>To avoid pre-mature aging, it is important to keep your carbon fiber product clean. Minimize exposure to the sun, and wax when necessary. This is especially important for dry carbon products, which are sold RAW and need immediate protection upon receipt.<br>-For hoods, for legal purpose you may need to purchase some hood pins to ensure your new hood stays closed during high-speed or aggressive driving, even if your <span style="color: rgb(43, 105, 209);"><a title="CMST Tuning Home Page" href="https://cmsttuning.com/" style="color: rgb(43, 105, 209);">CMST Tuning</a></span> hood features built-in latches.<br>Professional installation is always recommended if you are unsure of your abilities (make sure they check for fitment before starting the install). In some cases, drilling may be required.<br><span style="color: rgb(43, 105, 209);">-<a title="CMST Tuning Home Page" href="https://cmsttuning.com/" style="color: rgb(43, 105, 209);">CMST Tuning</a></span> parts are either made as " Vacuumed " carbon fiber. Wet carbon fiber has a shiny finish and is smooth. or made as "Pre-preg" carbon fiber, is often more pricy but does have a better strength to weight ratio. Pre-preg carbon also has slightly better weave quality, and is less prone to very minor defects. <br>Carbon fiber doors are strictly for off road and track use only, due to possible safety issues.</p>\n'
            '<p style="text-align: left;"> </p>\n'
            '<div style="text-align: left;"><br></div>'
        )
    },
    "EPR USA": {
        "content": (
            '<h3 style="text-align: left;">About <span style="color: rgb(43, 105, 209);"><a " title="EPR USA Home Page" style="color: rgb(43, 105, 209);">EPR USA</a></span></h3>\n'
            '<p style="text-align: left;"> </p>\n'
            '<p style="text-align: left;"><br><a " title="EPR USA Home Page"><span style="color: rgb(43, 105, 209);">EPR USA</span></a> is a cutting-edge company specializing in the design, manufacturing, and distribution of high-quality carbon fiber components for motorsports and high-performance vehicles. With a commitment to innovation and excellence, <a " title="EPR USA Home Page"><span style="color: rgb(43, 105, 209);">EPR USA</span></a> has become a trusted name among racing enthusiasts and professionals. Founded in 2004, the company offers a wide range of products, including aerodynamic parts, body panels, and custom accessories designed to enhance vehicle performance and aesthetics. Utilizing advanced carbon fiber technology, <a " title="EPR USA Home Page"><span style="color: rgb(43, 105, 209);">EPR USA</span></a> produces components that are not only lightweight but also incredibly strong and durable. Their expertise in carbon fiber fabrication allows them to deliver parts that significantly reduce vehicle weight while maintaining structural integrity. <a " title="EPR USA Home Page"><span style="color: rgb(43, 105, 209);">EPR USA</span></a>’s team is composed of skilled engineers and craftsmen dedicated to pushing the boundaries of automotive engineering. Known for their meticulous attention to detail, the company ensures that each part is rigorously tested for quality and reliability. <a " title="EPR USA Home Page"><span style="color: rgb(43, 105, 209);">EPR USA</span></a> serves a diverse clientele, from professional race teams to individual car enthusiasts looking to upgrade their vehicles. With a focus on customer satisfaction and performance, <a " title="EPR USA Home Page"><span style="color: rgb(43, 105, 209);">EPR USA</span></a> strives to deliver products that exceed expectations. As the automotive industry continues to evolve, <a " title="EPR USA Home Page"><span style="color: rgb(43, 105, 209);">EPR USA</span></a> remains at the forefront of carbon fiber innovation, setting new standards in the industry.<br></p>\n'
            '<div style="text-align: left;"><br></div>'
        )
    },
    "Future Design": {
        "content": (
            '<h3 style="text-align: center;">About <span style="color: rgb(43, 105, 209);"><a href="https://futuredesigncarbon.com/" title="Future Design Home Page" style="color: rgb(43, 105, 209);">Future Design</a></span></h3>\n'
            '<p style="text-align: left;"><br><a href="https://futuredesigncarbon.com/" title="Future Design Home Page"><span style="color: rgb(43, 105, 209);">Future Design</span></a> specializes in crafting premium carbon fiber lip kits, primarily for European luxury and performance vehicles. With manufacturing facilities in Taiwan, <a href="https://futuredesigncarbon.com/" title="Future Design Home Page"><span style="color: rgb(43, 105, 209);">Future Design</span></a> combines American innovation with top-tier international production standards to deliver premium, precision-engineered carbon fiber parts. Each of <a href="https://futuredesigncarbon.com/" title="Future Design Home Page"><span style="color: rgb(43, 105, 209);">Future Design</span></a>’s carbon fiber lip kits is meticulously designed to enhance aerodynamics, reduce weight, and elevate the visual appeal of high-end vehicles. At <a href="https://futuredesigncarbon.com/" title="Future Design Home Page"><span style="color: rgb(43, 105, 209);">Future Design</span></a>, quality and attention to detail are paramount. <a href="https://futuredesigncarbon.com/" title="Future Design Home Page"><span style="color: rgb(43, 105, 209);">Future Design</span></a> uses only the finest carbon fiber materials and advanced processes for superior strength and durability. The carbon kits are tailor-made for discerning owners of brands like BMW, Mercedes-Benz, Porsche, and Audi, delivering both style and performance upgrades. With a team that’s passionate about automotive excellence, <a href="https://futuredesigncarbon.com/" title="Future Design Home Page"><span style="color: rgb(43, 105, 209);">Future Design</span></a> ensures that every product meets rigorous standards and satisfies even the most demanding customers. A focus on innovation, precision, and client satisfaction is the paramount goal. <a href="https://futuredesigncarbon.com/" title="Future Design Home Page"><span style="color: rgb(43, 105, 209);">Future Design</span></a> is dedicated to helping drivers redefine their vehicles with quality carbon fiber parts that look visually stylish and are built to last. Explore <a href="https://futuredesigncarbon.com/" title="Future Design Home Page"><span style="color: rgb(43, 105, 209);">Future Design</span></a>’s carbon fiber solutions for a superior upgrade to your vehicle. For carbon fiber lip kits that elevate your car’s style and performance, trust <a href="https://futuredesigncarbon.com/" title="Future Design Home Page"><span style="color: rgb(43, 105, 209);">Future Design</span></a>’s expertise and commitment to excellence.<br></p>\n'
            '<div style="text-align: left;"><br></div>'
        )
    },
    "Karbel Carbon": {
        "content": (
            '<h3 style="text-align: center;">About <span style="color: rgb(43, 105, 209);"><a style="color: rgb(43, 105, 209);" title="Karbel Carbon Home Page" href="https://karbelcarbon.com/">Karbel Carbon</a> </span></h3>\n'
            '<p style="text-align: left;"><br></p>\n'
            '<p style="text-align: center;"><strong>Pre-preg Carbon Specialist</strong><br><br></p>\n'
            '<p style="text-align: left;">At <a href="https://karbelcarbon.com/" title="Karbel Carbon Home Page"><span style="color: rgb(43, 105, 209);">Karbel Carbon</span></a> we make sure to offer our clients the best quality of selection of carbon fiber parts, as well as provide them with superb customer service.</p>\n'
            '<p style="text-align: left;"><br>Our products are made of dry carbon fiber, which is third generation of carbon fiber material characterized by its lightweight and strength. The dry carbon fiber fabric is weaved with resin pre-impregnated carbon fiber called "Pre-preg" in carbon fiber industry. Pre-preg reaches optimal resin/carbon ratio to strive for its characteristics. Thus during the carbon parts manufacture process, there is no resin application needed when molding. This is why we call it “Dry” carbon fiber. Autoclave process is another important step to finish our product. In the autoclave, the high pressure and temperature are the key to our products’ tensile strength, which could be 15 times higher than steel\'s. Unlike the Wet carbon fiber where the resin is applied into carbon fiber cloth to form sturdy structure, dry carbon fiber parts are generally 50% lighter than those made of wet carbon fiber, and the strength of these two materials are also different. That is why carbon inlays and interiors use wet carbon fiber.</p>\n'
            '<p style="text-align: center;"><br></p>\n'
            '<div style="text-align: left;"><br></div>'
        )
    },
    "Robot Craftsman": {
        "content": (
            '<h3 style="text-align: left;">About&nbsp;<span style="color: rgb(43, 105, 209);"><a style="color: rgb(43, 105, 209);" title="Robot Craftsman Home Page" href="https://robotcraftsman.com/">Robot Craftsman</a></span></h3>\n'
            '<p style="text-align: left;"><br><a href="https://robotcraftsman.com/" title="Robot Craftsman Home Page"><span style="color: rgb(43, 105, 209);">Robot Craftsman</span></a> is an innovative automotive company specializing in widebody kits that push the boundaries of car design. Known for their precision engineering and unique aesthetics, <a href="https://robotcraftsman.com/" title="Robot Craftsman Home Page"><span style="color: rgb(43, 105, 209);">Robot Craftsman</span></a> reimagines vehicles by adding custom widebody kits that emphasize a sleek, aggressive stance. Each kit is designed with a commitment to quality and originality, allowing car enthusiasts to transform their vehicles into true works of art. By blending functionality with bold design, <a href="https://robotcraftsman.com/" title="Robot Craftsman Home Page"><span style="color: rgb(43, 105, 209);">Robot Craftsman</span></a> has established itself as a standout name in the world of automotive customization.<br>The company caters to a wide range of vehicles, including high-performance sports cars and luxury models, making their kits accessible to enthusiasts across various car cultures. <a href="https://robotcraftsman.com/" title="Robot Craftsman Home Page"><span style="color: rgb(43, 105, 209);">Robot Craftsman</span></a>\'s designs often incorporate aggressive bumpers, fender flares, sharp angles, and aerodynamic enhancements that enhance both visual appeal and road performance. With a dedication to craftsmanship and attention to detail, <a href="https://robotcraftsman.com/" title="Robot Craftsman Home Page"><span style="color: rgb(43, 105, 209);">Robot Craftsman</span></a> aims to create a memorable experience for each customer, encouraging them to embrace creativity in car customization. Their products are often featured at major automotive shows, where they showcase cutting-edge builds that captivate audiences. <a href="https://robotcraftsman.com/" title="Robot Craftsman Home Page"><span style="color: rgb(43, 105, 209);">Robot Craftsman</span></a> continues to grow its reputation globally, inspiring car enthusiasts to take pride in uniquely tailored, high-impact designs.<br></p>\n'
            '<div style="text-align: left;"><br></div>'
        )
    },
   "TAKD Carbon": {
    "content": (
        '<h3>About <a title="TAKD Carbon Home Page" href="https://takdcarbon.com/"><span style="color: rgb(43, 105, 209);">TAKD Carbon</span></a></h3>\n'
        '<p> </p>\n'
        '<div>\n'
        '<a title="TAKD Carbon Home Page" href="https://takdcarbon.com/"><span style="color: rgb(43, 105, 209);">TAKD Carbon</span></a> mainly focuses on small detail, durable, and fashionable Carbon Fiber Parts for your cool ride! Offered in Pre-Preg Carbon Fiber (Dry), <a href="https://takdcarbon.com/" title="TAKD Carbon Home Page"><span style="color: rgb(43, 105, 209);">TAKD Carbon</span></a> aims to meet all standards of good looks, sleek and aggressive design, lightweight functionalities, and durability for your ride. <br>\n'
        '</div>\n'
        '<div><br></div>\n'
        '<div><br></div>\n'
        '<div><br></div>\n'
        '</div>'
    )
},
    "Yofer USA": {
        "content": (
            '<h3><span style="color: rgb(43, 105, 209);"><a href="https://yoferusa.com/" title="Yofer USA Home Page">About Yofer USA</a></span></h3>\n'
            '<div><a href="https://yoferusa.com/" title="Yofer USA Home Page"><span style="color: rgb(43, 105, 209);">Yofer USA</span></a> specializes in the modern ambient design of pp polyurethane bumpers and Pre Preg Carbon Fiber pieces. &nbsp;Mastering the design beyond the border of “unique”, <a href="https://yoferusa.com/" title="Yofer USA Home Page"><span style="color: rgb(43, 105, 209);">Yofer USA</span></a> has gone above and beyond to be the “needle in the haystack” with modern and creative pieces compared to other brands.&nbsp;</div>\n'
            '<figure class="table"><br></figure>'
        )
    },
    "DuPont Tech":{
        "content":(
            '<h3 style="text-align: left;">About <span style="color: rgb(43, 105, 209);">DuPont Tech</span></h3>'
'<p style="text-align: left;"> </p>'
'<p style="text-align: left;"><br>DuPont Tech is a leading manufacturer of high-quality car bumpers and body parts, proudly serving the automotive industry since 1999. Founded by Charles DuPont, the company was built on a vision of precision, durability, and innovation. Over the years, DuPont Tech has earned a reputation for producing the best bumpers in the industry. DuPont Tech&apos;s products are crafted using the highest-grade materials, ensuring exceptional strength and longevity. Each product is engineered with meticulous attention to detail, offering highly accurate mounting points for a perfect fit every time. Trusted by professionals and car enthusiasts alike, DuPont bumpers deliver unmatched performance and reliability. DuPont Tech combines cutting-edge technology with expert craftsmanship to set a new standard in bumpers and bodykits manufacturing.<br></p>'
'<div style="text-align: left;"><br></div>'
        )
    }
}