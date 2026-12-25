using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

namespace Mumei
{
    public partial class GameBootstrap
    {
        static readonly Color Ink = new Color(.18f,.11f,.07f);
        static readonly string[] Origins = { "japanese", "european", "chinese" };
        static readonly string[] Countries = { "日本", "歐洲", "中國" };
        static readonly string[] Weapons = { "木刀", "木棍", "木杖" };
        static readonly string[] Crests = { "黑面白瞳", "灰燼之翼", "殘月", "曙光", "孤星", "稜石", "金花" };
        int originIndex, crest;
        AudioSource music, effects;
        AudioClip clickSound, impactSound;
        static readonly Color[] Dyes = { new Color(.65f,.09f,.13f),new Color(.1f,.34f,.55f),new Color(.16f,.44f,.32f),new Color(.34f,.22f,.47f) };
        static readonly Color[] Metals = { new Color(.08f,.09f,.14f),new Color(1,.8f,.39f),Color.white };

        // V16 coordinates use a 640 x 360 frame with its origin at the top left.
        static Vector2 AtPage(float x, float y) => new Vector2(x * 2 - 640, 360 - y * 2);

        void Page(int number, UnityAction back, UnityAction next = null)
        {
            ClearTemp(_mapRoot);
            var page = CreateImage(_mapRoot,"V16_"+number,Vector2.zero,new Vector2(1280,720));
            page.sprite = LoadSprite("v16_"+number);
            Hotspot("返回",67,328,82,30,back);
            if (next != null) Hotspot(number == 6 ? "出發" : "下一步",573,330,82,30,next);
        }

        Button Hotspot(string name,int x,int y,int w,int h,UnityAction click)
        {
            var button = CreateButton(_mapRoot,name,AtPage(x,y),new Vector2(2*w,2*h),click);
            button.image.sprite = null;
            button.image.type = Image.Type.Simple;
            button.image.color = Color.clear;
            button.GetComponentInChildren<Text>().text = "";
            return button;
        }

        Button Tab(string label,int x,int y,int w,int h,bool selected,UnityAction click)
        {
            var b = CreateButton(_mapRoot,label,AtPage(x,y),new Vector2(2*w,2*h),click);
            Frame(b.image,selected ? "wine" : "vellum");
            var text = b.GetComponentInChildren<Text>();
            text.fontSize = 21;
            if (!selected)
            {
                text.color = Ink;
                text.GetComponent<Outline>().enabled = false;
            }
            return b;
        }

        Text Caption(string value,int x,int y,int width,bool light = false)
        {
            var t = CreateText(_mapRoot,"Caption",19,TextAnchor.MiddleCenter,AtPage(x,y),new Vector2(2*width,38),value);
            t.supportRichText = false;
            t.raycastTarget = false;
            t.GetComponent<Outline>().enabled = light;
            t.color = light ? Color.white : Ink;
            return t;
        }

        void Portrait(PlayerProgress player,int x,int y,int height)
        {
            var image = CreateImage(_mapRoot,"Portrait",AtPage(x,y),new Vector2(height*1.2f,2*height));
            image.sprite = LoadSprite(player.Portrait.Replace("char_v16_","ashen_"));
            image.preserveAspect = true;
            image.raycastTarget = false;
            if (player.AshHood) image.color = new Color(.72f,.77f,.84f);
            Dress(image,player);
        }

        void Dress(Image image,PlayerProgress player)
        {
            string origin = player.Portrait.Replace("char_v16_","").Replace("ashen_","");
            void Layer(string part,int choice,Color first,Color second)
            {
                if (choice == 0) return;
                var overlay = CreateImage(image.transform,part,Vector2.zero,image.rectTransform.sizeDelta);
                overlay.sprite = LoadSprite(origin+"_"+part);
                overlay.color = choice == 1 ? first : second;
                overlay.preserveAspect = true;
                overlay.raycastTarget = false;
            }
            Layer("cloth",player.Cloth,Dyes[2],Dyes[0]);
            Layer("hood",player.Hood,new Color(.65f,.7f,.78f),Dyes[0]);
            Layer("hair",player.Hair,new Color(.28f,.13f,.08f),Color.white);
            Layer("mask",player.Mask,Metals[1],new Color(.63f,.84f,.95f));
            Layer("skin",player.Skin,new Color(.72f,.4f,.25f),new Color(1,.86f,.76f));
            if (!image.sprite) return;
            bool jp = origin=="japanese", eu = origin=="european";
            var size = image.rectTransform.sizeDelta;
            float aspect = image.sprite.rect.width / image.sprite.rect.height;
            float scale = Mathf.Min(size.y,size.x/aspect)/460f;
            float half = aspect*230;
            Image Piece(string key,float x,float y,float w,float h)
            {
                var part = CreateImage(image.transform,key,new Vector2(x-half,230-y)*scale,new Vector2(w,h)*scale);
                part.sprite = LoadSprite(key);
                part.raycastTarget = false;
                return part;
            }
            float chest = 138;
            if (player.Armor?.IsArmor == true) Piece("worn_mail",chest,137,121,104);
            if (player.Helmet?.IsHelmet == true) Piece("worn_helm",153,46,94,92);
            if (player.HasJob) Piece("worn_"+player.Job.Id,chest-21,197,35,35);
            if (player.HasWeapon)
            {
                string id = player.Weapon.Id=="starter_japanese" ? "wooden_blade" : player.Weapon.Id;
                float length = id=="starter_chinese" ? 225 : id=="starter_european" ? 139 : 183;
                var weapon = Piece("held_"+id,207,250,length*.2f,length);
                weapon.rectTransform.pivot = new Vector2(.5f,.85f);
                weapon.rectTransform.localRotation = Quaternion.Euler(0,0,jp ? 29 : eu ? 34 : 22);
            }
            if (player.HasShield) Piece("worn_round_shield",70,246,111,115);
            else if (player.HasSecondWeapon)
            {
                var id = player.SecondWeapon.Id;
                var offhand = Piece("offhand",70,250,32,160);
                offhand.sprite = LoadSprite("held_"+(id=="starter_japanese" ? "wooden_blade" : id));
                offhand.rectTransform.pivot = new Vector2(.5f,.85f);
                offhand.rectTransform.localRotation = Quaternion.Euler(0,0,-24);
            }
        }

        void Settings()
        {
            Page(3,() => { PlayerPrefs.Save(); ShowTitle(); });
            void Volume(int y,string key,float initial)
            {
                var track = CreateImage(_mapRoot,key,AtPage(343,y),new Vector2(370,32));
                track.color = Color.clear;
                var bar = CreateImage(track.transform,"Track",Vector2.zero,new Vector2(370,8));
                bar.color = Ink;
                var knob = CreateImage(track.transform,"Handle",Vector2.zero,new Vector2(24,28));
                knob.color = new Color(.54f,.11f,.12f);
                var slider = track.gameObject.AddComponent<Slider>();
                slider.handleRect = knob.rectTransform;
                slider.targetGraphic = knob;
                slider.value = PlayerPrefs.GetFloat(key,initial);
                var value = Caption(Mathf.RoundToInt(slider.value*100).ToString(),470,y,34);
                slider.onValueChanged.AddListener(v =>
                {
                    value.text = Mathf.RoundToInt(v*100).ToString();
                    PlayerPrefs.SetFloat(key,v);
                    if (key == "mumei.effects") effects.volume = v;
                    else music.volume = v;
                });
            }
            Volume(81,"mumei.music",.7f);
            Volume(131,"mumei.effects",.8f);
            Tab("全螢幕",296,181,84,24,Screen.fullScreen,() => { Screen.fullScreen = true; StartCoroutine(RefreshDisplay()); });
            Tab("視窗",393,181,84,24,!Screen.fullScreen,() => { Screen.fullScreen = false; StartCoroutine(RefreshDisplay()); });
            Caption("繁體中文",356,231,145);
        }

        System.Collections.IEnumerator RefreshDisplay()
        {
            yield return null;
            if (_mapRoot.Find("V16_3")) Settings();
        }

        void Identity()
        {
            Page(4,() => Slots(true),() => Appearance(Origins[originIndex],Weapons[originIndex]));
            _progress.Portrait = "ashen_" + Origins[originIndex];
            var field = CreateImage(_mapRoot,"Name",AtPage(193,83),new Vector2(327,40));
            field.color = Color.clear;
            var name = field.gameObject.AddComponent<InputField>();
            name.textComponent = CreateText(field.transform,"Value",21,TextAnchor.MiddleLeft,Vector2.zero,new Vector2(310,38),"");
            name.textComponent.supportRichText = false;
            name.characterLimit = 10;
            name.text = _progress.HeroNameZh;
            var summary = Caption(name.text,520,242,145);
            name.onValueChanged.AddListener(v => summary.text = _progress.HeroNameZh = v);
            for (int i=0;i<3;i++)
            {
                int choice = i;
                Tab(Countries[i]+"\n"+Weapons[i],149+i*92,126,83,49,originIndex==i,() => { originIndex=choice; Identity(); });
            }
            Portrait(_progress,520,159,132);
            Caption(Countries[originIndex]+"　"+Weapons[originIndex],520,258,145);
            void Story(int y,string[] choices,int index,UnityAction<int> change)
            {
                Caption(choices[index],250,y,232);
                Caption(choices[index],520,273+(y-186)/3,146).fontSize = 16;
                Hotspot("上一項",117,y,22,26,() => { change((index+choices.Length-1)%choices.Length); Identity(); });
                Hotspot("下一項",382,y,22,26,() => { change((index+1)%choices.Length); Identity(); });
            }
            Story(186,new[]{"農家子弟","山村樵夫","市集小販"},_progress.Birth,v=>_progress.Birth=v);
            Story(225,new[]{"在村中習武","在林間採藥","隨船遠行"},_progress.Youth,v=>_progress.Youth=v);
            Story(264,new[]{"家鄉遭戰火摧毀","追尋失散親人","尋找安身之所"},_progress.Motive,v=>_progress.Motive=v);
        }

        void Look()
        {
            Page(5,Identity,Banner);
            Caption(_progress.HeroNameZh+"・"+Countries[originIndex],162,79,99,true).fontSize=16;
            Portrait(_progress,161,187,198);
            Choice("頭飾",89,new[]{"補丁頭套","霜灰頭套","酒紅頭套"},_progress.Hood,v=>_progress.Hood=v,Look);
            Choice("髮色",131,new[]{"藏於頭套","栗色","銀白"},_progress.Hair,v=>_progress.Hair=v,Look);
            Choice("面具",174,new[]{"黑面白瞳","鎏金護面","冷鐵護面"},_progress.Mask,v=>_progress.Mask=v,Look);
            Choice("膚色",216,new[]{"自然","古銅","淺色"},_progress.Skin,v=>_progress.Skin=v,Look);
            Choice("服裝",259,new[]{"原色補丁布衣","松林布衣","赤土布衣"},_progress.Cloth,v=>_progress.Cloth=v,Look);
            Hotspot("隨機",559,284,71,22,() =>
            {
                _progress.Hood=Random.Range(0,3);
                _progress.Hair=Random.Range(0,3);
                _progress.Mask=Random.Range(0,3);
                _progress.Skin=Random.Range(0,3);
                _progress.Cloth=Random.Range(0,3);
                Look();
            });
        }

        void Choice(string key,int y,string[] names,int index,UnityAction<int> select,UnityAction refresh)
        {
            Caption(names[index],494,y,170);
            void Shift(int delta)
            {
                select((index+names.Length+delta)%names.Length);
                refresh();
            }
            Hotspot("上一"+key,394,y,24,28,()=>Shift(-1));
            Hotspot("下一"+key,544,y,124,28,()=>Shift(1));
            Hotspot("切換"+key,444,y,76,28,()=>Shift(-1));
        }

        void DrawStandard(Transform parent,Vector2 pos,float width)
        {
            var cloth = CreateImage(parent,"Standard",pos,new Vector2(width,width*1.5625f));
            cloth.sprite = LoadSprite("standard_"+_progress.FlagShape);
            cloth.color = Dyes[_progress.FlagColor];
            cloth.raycastTarget = false;
            var mark = CreateImage(cloth.transform,"Crest",new Vector2(0,width*.12f),Vector2.one*width*.52f);
            mark.sprite = LoadSprite("crest_"+_progress.Emblem);
            mark.color = Metals[_progress.EmblemColor];
            mark.raycastTarget = false;
        }

        void Banner()
        {
            Page(6,Look,() => Depart(Crests[crest]));
            Caption(Crests[crest],162,79,99,true);
            Choice("旗形",90,new[]{"燕尾旗","方旗","尖旗"},_progress.FlagShape,v=>_progress.FlagShape=v,Banner);
            Choice("底色",125,new[]{"深紅","海藍","松綠","暮紫"},_progress.FlagColor,v=>_progress.FlagColor=v,Banner);
            Choice("圖案",159,Crests,crest,v=>crest=v,Banner);
            Choice("圖案顏色",194,new[]{"墨黑","鎏金","象牙白"},_progress.EmblemColor,v=>_progress.EmblemColor=v,Banner);
            _progress.Emblem = crest;
            DrawStandard(_mapRoot,AtPage(161,202),252);
            for (int i=0;i<Crests.Length;i++)
            {
                int choice=i;
                var b = Hotspot(Crests[i],418+i*27,236,24,24,() => { crest=choice; Banner(); });
                b.image.sprite = LoadSprite("crest_"+i);
                b.image.color = i==crest ? Dyes[0] : Ink;
            }
            Hotspot("隨機",559,284,71,22,() =>
            {
                crest=Random.Range(0,7);
                _progress.FlagShape=Random.Range(0,3);
                _progress.FlagColor=Random.Range(0,Dyes.Length);
                _progress.EmblemColor=Random.Range(0,Metals.Length);
                Banner();
            });
        }
    }
}
